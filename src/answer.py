import json
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from search import search

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-3.1-flash-lite"
N_CARDS = 8
HISTORY_TURNS = 3   # how many earlier question/answer pairs the bot remembers

STUDENT_TYPES = ["Self-financed", "Stipendium Hungaricum scholar", "Not sure"]
SH_SLOTS = {"Self-financed": 0, "Not sure": 2, "Stipendium Hungaricum scholar": 4}

STUDENT_NOTES = {
    "Self-financed": "The student is self-financed (pays tuition, no scholarship). "
                     "Do not apply scholarship rules.",
    "Stipendium Hungaricum scholar": "The student holds a Stipendium Hungaricum scholarship.",
    "Not sure": "The student has not said whether they are self-financed or on a scholarship. "
                "Do not assume. Mention scholarship-specific rules only if the question is "
                "about scholarships or it clearly changes the answer.",
}

FALLBACK_CHAT = ("I'm PolicyPal. Ask me about exams, attendance, thesis, tuition and fees, "
                 "admission, or scholarship rules at your university.")


def not_found(answer):
    return "couldn't find" in answer.lower() or "could not find" in answer.lower()


def _generate(prompt, as_json=False):
    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0) if as_json else None
    reply = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    return (reply.text or "").strip()


def _recent(history, turns):
    lines = []
    for m in (history or [])[-turns * 2:]:
        who = "Student" if m["role"] == "user" else "PolicyPal"
        lines.append(f"{who}: {m['content'][:600]}")
    return "\n".join(lines)


def route(question, history):
    """Front desk. Decides if a message needs a rules lookup or is just chat.
    Returns ("rules", standalone_question) or ("chat", reply_text)."""
    prompt = f"""You are the front desk of PolicyPal, an assistant that answers questions about
university rules, tuition and fees, admission, and scholarship rules for students in Hungary.

Read the student's LATEST MESSAGE (use the conversation for context) and return JSON:
{{"type": "rules" or "chat", "question": "...", "reply": "..."}}

- "rules": the message asks something that needs looking up in university or scholarship rules,
  or is a follow-up to such a question (for example "as a self-financed student", "and for master's?").
  Put a complete standalone question in "question": resolve follow-ups using the earlier turns and keep
  the topic and the student's situation. Then add a few likely search keywords or synonyms as used in
  official regulations (for example: stipend -> monthly scholarship amount, allowance, HUF;
  fail -> unsuccessful, retake, repeat; fees -> tuition, payment). Leave "reply" empty.
- "chat": anything else. Greetings in any spelling or language ("hy", "hii", "salam"), thanks,
  goodbyes, "how are you", questions about the assistant, jokes, unrelated topics, gibberish.
  Put a short, warm reply (1 to 2 sentences) in "reply", in the student's language if it is clear.
  For unrelated topics, say you only know university and scholarship rules in Hungary and give a couple
  of example topics (exams, attendance, thesis, tuition, admission, scholarships). Never state any rule
  or fact in a chat reply. Leave "question" empty.

CONVERSATION SO FAR:
{_recent(history, HISTORY_TURNS) or "(none)"}

LATEST MESSAGE: {question}"""
    try:
        data = json.loads(_generate(prompt, as_json=True))
        if data.get("type") == "chat":
            return "chat", (data.get("reply") or "").strip() or FALLBACK_CHAT
        return "rules", (data.get("question") or "").strip() or question
    except Exception:
        return "rules", question


def build_prompt(question, cards, student_type, history):
    context = "\n\n".join(
        f"[{i}] ({c['university']}, {c['document']}, page {c['page']})\n{c['text']}"
        for i, c in enumerate(cards, start=1)
    )
    earlier = _recent(history, 2)
    return f"""You are PolicyPal, an assistant that helps students in Hungary understand
university rules, tuition and fees, admission, and scholarship rules.

STUDENT: {STUDENT_NOTES.get(student_type, STUDENT_NOTES["Not sure"])}

RULES:
- Answer ONLY using the numbered passages below. Do not use outside knowledge.
- If the passages do not clearly answer the question, say: "I couldn't find this in the documents."
  Then, only if something related is in the passages, say briefly what it covers.
- Never start with scholarship rules unless the question is about scholarships.
- Use plain, simple English. Keep it short: 2 to 5 sentences.
- After each fact, cite the passage number in brackets, like [1] or [2][3].
- If passages from different sources disagree, say so instead of mixing them.
- Do not give legal or visa advice. Do not tell the student to contact the international
  office, because the app already shows that note.

EARLIER IN THIS CHAT (context only, never cite it):
{earlier or "(nothing yet)"}

PASSAGES:
{context}

QUESTION: {question}"""


def ask(question, university, history=None, student_type="Not sure"):
    kind, text = route(question, history)
    if kind == "chat":
        return text, []
    cards = search(text, university, n=N_CARDS, sh_n=SH_SLOTS.get(student_type, 2))
    prompt = build_prompt(text, cards, student_type, history)
    try:
        answer = _generate(prompt) or "I couldn't generate an answer. Please try again."
    except Exception as e:
        answer = f"Sorry, the answer service is unavailable right now. ({type(e).__name__})"
    return answer, cards


if __name__ == "__main__":
    uni = sys.argv[1]
    question = " ".join(sys.argv[2:])
    answer, cards = ask(question, uni)
    print("\nQ:", question, "|", uni, "\n")
    print(answer)
    print("\nSources:")
    for i, c in enumerate(cards, start=1):
        print(f"  [{i}] {c['university']}, page {c['page']}")
