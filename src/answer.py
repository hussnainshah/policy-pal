import os
import re
import sys
from dotenv import load_dotenv
from google import genai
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

GREETINGS = {"hi", "hii", "hello", "hey", "hola", "yo", "good morning", "good afternoon",
             "good evening", "hi there", "hello there", "hey there"}
THANKS = {"thanks", "thank you", "thx", "ty", "thanks a lot", "thank you so much", "ok thanks", "okay thanks"}


def smalltalk_reply(question):
    cleaned = re.sub(r"[^a-z ]", "", question.lower()).strip()
    if cleaned in GREETINGS:
        return ("Hi! I'm PolicyPal. Ask me about exams, attendance, thesis rules, tuition and fees, "
                "or how applying works at your university.")
    if cleaned in THANKS:
        return "You're welcome! Ask me anything else about the rules."
    return None


def not_found(answer):
    return "couldn't find" in answer.lower() or "could not find" in answer.lower()


def _generate(prompt):
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    return (reply.text or "").strip()


def _recent(history, turns):
    lines = []
    for m in (history or [])[-turns * 2:]:
        who = "Student" if m["role"] == "user" else "PolicyPal"
        lines.append(f"{who}: {m['content'][:600]}")
    return "\n".join(lines)


def standalone_question(question, history):
    """Turn a follow-up like 'as a self finance student' into a complete question."""
    if not history:
        return question
    prompt = f"""Rewrite the student's latest message as one complete, standalone question that
makes sense without the conversation. Keep any details from earlier turns that matter
(the topic, and the student's situation such as self-financed). Output only the question.

CONVERSATION:
{_recent(history, HISTORY_TURNS)}

LATEST MESSAGE: {question}"""
    try:
        return _generate(prompt) or question
    except Exception:
        return question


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
    small = smalltalk_reply(question)
    if small:
        return small, []
    standalone = standalone_question(question, history)
    cards = search(standalone, university, n=N_CARDS, sh_n=SH_SLOTS.get(student_type, 2))
    prompt = build_prompt(standalone, cards, student_type, history)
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
