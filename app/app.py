import html
import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))
from answer import ask, not_found, STUDENT_TYPES
from resources import LINKS, SCHOLARSHIP_LINK

import json
_unis = Path(__file__).resolve().parent.parent / "build" / "universities.json"
try:
    UNIVERSITIES = json.loads(_unis.read_text())
except Exception:
    UNIVERSITIES = ["University of Miskolc", "BME", "ELTE", "University of Debrecen", "University of Szeged"]
MAX_QUESTIONS = 20   # per visitor session, protects the free API quota
EXAMPLES = [
    "How many times can I retake a failed exam?",
    "What are the attendance rules?",
    "How do I pay tuition as a self-financed student?",
    "What are the rules for the thesis defense?",
]

PALETTES = {
    "dark": {
        "bg": "#1A110B", "panel": "#241812", "line": "#3A2A1E", "text": "#F1E8D8",
        "muted": "#BFB29C", "orange": "#E0561B", "dialog": "#1F150E", "srctext": "#D8CCB8",
        "foot": "#8F8070", "tint": "rgba(255,255,255,0.03)", "glow": "rgba(60,90,45,0.22)",
    },
    "light": {
        "bg": "#EFE8DA", "panel": "#F7F2E7", "line": "#C9BBA0", "text": "#1F150E",
        "muted": "#6B5A48", "orange": "#D4500F", "dialog": "#F7F2E7", "srctext": "#4A3B2C",
        "foot": "#6B5A48", "tint": "rgba(31,21,14,0.04)", "glow": "rgba(212,80,15,0.12)",
    },
}

st.set_page_config(page_title="PolicyPal", layout="wide", initial_sidebar_state="collapsed")

if "theme" not in st.session_state:
    st.session_state.theme = "dark"
theme = st.session_state.theme

# ---------- palette for the active theme ----------
vars_css = ":root {" + "".join(f"--{k}: {v};" for k, v in PALETTES[theme].items()) + "}"
st.markdown(f"<style>{vars_css}</style>", unsafe_allow_html=True)

# ---------- main styles (colors come from the palette above) ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Fraunces:ital,wght@1,500&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ---------- base ---------- */
.stApp, p, li, label, input, textarea { font-family: 'Inter', sans-serif; }
.stApp { background: radial-gradient(circle at 100% 100%, var(--glow) 0, transparent 45%), var(--bg); }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
hr { border-color: var(--line) !important; }

/* ---------- page width: content and search bar share the same margins ---------- */
.block-container { padding-top: 1rem; max-width: 100% !important; padding-left: 4rem !important; padding-right: 4rem !important; }
[data-testid="stBottomBlockContainer"] { max-width: 100% !important; padding-left: 4rem !important; padding-right: 4rem !important; }
@media (max-width: 700px) {
  .block-container, [data-testid="stBottomBlockContainer"] { padding-left: 1rem !important; padding-right: 1rem !important; }
}

/* ---------- hero ---------- */
.hero { padding: 26px 4px 30px 4px; }
.hero-rule { border-bottom: 1px solid var(--line); margin: 0 0 26px 0; }
.tag { display: inline-block; border: 1px solid var(--line); padding: 5px 12px;
       font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; letter-spacing: 0.14em;
       text-transform: uppercase; color: var(--text); background: var(--tint); }
.tag i { display: inline-block; width: 7px; height: 7px; border-radius: 50%;
         background: var(--orange); margin-right: 8px; }
.hero h1 { font-family: 'Archivo Black', sans-serif !important; font-weight: 400 !important;
           font-size: 3.8rem !important; line-height: 1.0 !important; margin: 20px 0 0 0 !important;
           padding: 0 !important; color: var(--text) !important; letter-spacing: -1px; }
.hero .italic { font-family: 'Fraunces', serif; font-style: italic; font-weight: 500;
                font-size: 2.6rem; color: var(--orange); display: block; line-height: 1.1;
                margin: 6px 0 16px 0; }
.hero p { color: var(--muted) !important; font-size: 1.05rem; margin: 0; max-width: 600px; }

.label { font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; letter-spacing: 0.14em;
         text-transform: uppercase; color: var(--orange); font-weight: 700; margin: 4px 0 12px 0; }

/* ---------- university card (right) ---------- */
.uni-card { border: 1px solid var(--line); background: var(--panel); padding: 20px 20px 18px 20px;
            margin-bottom: 12px; border-top: 3px solid var(--orange); }
.uni-card .k { font-family: 'JetBrains Mono', monospace; color: var(--orange); font-size: 0.72rem;
               letter-spacing: 0.14em; text-transform: uppercase; font-weight: 700; }
.uni-card .name { font-family: 'Archivo Black', sans-serif; font-size: 1.5rem; line-height: 1.15;
                  margin: 10px 0 10px 0; color: var(--text); }
.uni-card .v { color: var(--muted); font-size: 0.86rem; }
[data-testid="stRadio"] label p { color: var(--text); font-size: 0.88rem; }

/* ---------- official links ---------- */
a.ext { display: block; padding: 9px 12px; margin-top: 8px; border: 1px solid var(--line);
        background: var(--tint); color: var(--text) !important; text-decoration: none !important;
        font-size: 0.84rem; transition: all 0.15s ease; }
a.ext:hover { border-color: var(--orange); color: var(--orange) !important; }
.helpbox { margin: 12px 0 4px 0; padding: 12px 14px; border-left: 3px solid var(--orange);
           background: var(--bg); color: var(--text); }

/* ---------- buttons ---------- */
.stButton > button { background: transparent; color: var(--text); border: 1.5px solid var(--text);
                     border-radius: 0; padding: 13px 16px; font-family: 'JetBrains Mono', monospace;
                     letter-spacing: 0.04em; text-transform: uppercase; transition: all 0.15s ease; }
.stButton > button p { font-family: 'JetBrains Mono', monospace; font-size: 0.76rem;
                       color: inherit; text-align: left; }
.stButton > button:hover { background: var(--orange); color: #FFFFFF; border-color: var(--orange); }
.st-key-change button { background: var(--orange); border-color: var(--orange); color: #FFFFFF; }
.st-key-change button:hover { background: var(--text); color: var(--bg); border-color: var(--text); }

/* ---------- popup ---------- */
[data-testid="stDialog"] [role="dialog"] { background: var(--dialog); border: 1px solid var(--line); border-radius: 0; }
[data-testid="stDialog"] h2 { font-family: 'Archivo Black', sans-serif; font-weight: 400; font-size: 1.6rem; color: var(--text); }

/* ---------- chat ---------- */
[data-testid="stChatMessage"] { background: var(--panel); border: 1px solid var(--line);
                                border-left: 3px solid var(--orange); border-radius: 0; padding: 14px 18px; }
[data-testid="stBottom"] > div { background: var(--bg); padding-left: 0 !important; padding-right: 0 !important; max-width: 100% !important; }
[data-testid="stChatInput"] { border-radius: 0; border: 1.5px solid var(--line); background: var(--panel); }

/* ---------- sources ---------- */
[data-testid="stExpander"] { border: 1px solid var(--line); border-radius: 0; background: transparent; }
.source { border: 1px solid var(--line); border-left: 4px solid var(--orange); background: var(--bg);
          padding: 10px 16px; margin: 10px 0; font-size: 0.9rem; color: var(--srctext); }
.source b { font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; color: var(--text); }

.footnote { font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; letter-spacing: 0.06em;
            text-transform: uppercase; color: var(--foot); }
</style>
""", unsafe_allow_html=True)

# ---------- extra overrides so Streamlit's own text turns dark in the cream theme ----------
if theme == "light":
    st.markdown("""
<style>
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li,
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p,
[data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span,
[data-testid="stCaptionContainer"] p, [data-testid="stSpinner"] p, [data-testid="stSpinner"] span
{ color: var(--text) !important; }
.hero p { color: var(--muted) !important; }
[data-testid="stChatInput"] textarea { color: var(--text) !important; }
[data-testid="stDialog"] button svg { color: var(--text) !important; }
</style>
""", unsafe_allow_html=True)

# From Uiverse.io by Madflows - https://uiverse.io/Madflows/fresh-fireant-15
# MIT License, Copyright (c) Madflows (Folarin Lawal)
# Adapted: the HTML checkbox switch is drawn on a Streamlit button and scoped to .st-key-theme_toggle.
#   .switch-label       -> the button itself
#   .slider             -> button::before
#   .slider::before     -> button::after (moon knob; a plain disc once "checked")
# "checked" = cream theme, "unchecked" = dark theme.
checked = theme == "light"
slider_bg = "var(--light)" if checked else "transparent"
knob_move = "translateX(50px)" if checked else "none"
knob_shadow = "none" if checked else "inset 12px -4px 0px 0px var(--light)"

st.markdown(f"""
<style>
/* From Uiverse.io by Madflows - https://uiverse.io/Madflows/fresh-fireant-15
   MIT License, Copyright (c) Madflows (Folarin Lawal) */
.st-key-theme_toggle {{
  display: flex;
  justify-content: flex-end;
  margin-top: 26px;   /* lines the switch up with the tag in the heading */
  --light: #F1E8D8;   /* cream */
  --dark: #3A2A1E;    /* brown */
}}

.st-key-theme_toggle button,
.st-key-theme_toggle button:hover,
.st-key-theme_toggle button:focus,
.st-key-theme_toggle button:active {{
  position: relative !important;
  width: 100px !important;
  min-width: 100px !important;
  height: 50px !important;
  min-height: 50px !important;
  padding: 0 !important;
  margin: 0 !important;
  background: var(--dark) !important;
  border: 3px solid var(--dark) !important;
  border-radius: 25px !important;
  box-shadow: none !important;
  cursor: pointer;
}}
.st-key-theme_toggle button > div,
.st-key-theme_toggle button p {{ display: none !important; }}
.st-key-theme_toggle button:focus-visible {{ outline: 2px solid var(--orange); outline-offset: 3px; }}

/* the slider */
.st-key-theme_toggle button::before {{
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border-radius: 25px;
  background-color: {slider_bg};
  transition: 0.3s;
}}

/* the moon / sun knob */
.st-key-theme_toggle button::after {{
  content: "";
  position: absolute;
  top: 10px;
  left: 10px;
  width: 25px;
  height: 25px;
  border-radius: 50%;
  background-color: var(--dark);
  box-shadow: {knob_shadow};
  transform: {knob_move};
  transition: 0.3s;
}}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "count" not in st.session_state:
    st.session_state.count = 0


@st.dialog("Choose your university")
def pick_university():
    st.write("PolicyPal answers using your university's own regulations. You can change this any time.")
    for uni in UNIVERSITIES:
        if st.button(uni, key=f"pick_{uni}", use_container_width=True):
            st.session_state.university = uni
            st.rerun()


def link_html(uni, include_scholarship=False):
    items = list(LINKS.get(uni, []))
    if include_scholarship:
        items.append(SCHOLARSHIP_LINK)
    return "".join(
        f'<a class="ext" href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">'
        f'{html.escape(label)} &rarr;</a>'
        for label, url in items
    )


def show_sources(cards):
    with st.expander(f"Sources ({len(cards)} passages)"):
        for i, c in enumerate(cards, start=1):
            snippet = html.escape(c["text"][:450]) + "..."
            st.markdown(
                f'<div class="source"><b>[{i}] {html.escape(c["university"])}, page {c["page"]}</b>'
                f'<br>{snippet}</div>',
                unsafe_allow_html=True,
            )


university = st.session_state.get("university")

# ---------- heading (left) and theme switch (right), side by side ----------
tag_text = f"Answering for {html.escape(university)}" if university else "Choose a university to start"
head_left, head_right = st.columns([5, 1.3])

with head_left:
    st.markdown(f"""
    <div class="hero">
      <span class="tag"><i></i>{tag_text}</span>
      <h1>PolicyPal:</h1>
      <span class="italic">Because nobody reads page 247.</span>
      <p>Your partner in understanding rules and regulations in Hungary.</p>
    </div>
    """, unsafe_allow_html=True)

with head_right:
    if st.button("Toggle theme", key="theme_toggle", help="Switch between the dark and cream theme"):
        st.session_state.theme = "light" if theme == "dark" else "dark"
        st.rerun()

st.markdown('<div class="hero-rule"></div>', unsafe_allow_html=True)

main, side = st.columns([2.4, 1], gap="large")

# ---------- right card ----------
with side:
    st.markdown(f"""
    <div class="uni-card">
      <div class="k">Your university</div>
      <div class="name">{html.escape(university) if university else "Not selected"}</div>
      <div class="v">Rules for your university come first in every answer.</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="label">I am</div>', unsafe_allow_html=True)
    student_type = st.radio("Student type", STUDENT_TYPES, index=2, key="student_type",
                            label_visibility="collapsed")
    change_clicked = st.button("Change university", use_container_width=True, key="change")
    if st.button("Clear chat", use_container_width=True, key="clear"):
        st.session_state.messages = []
        st.rerun()
    _side_links = link_html(university, include_scholarship=(student_type != "Self-financed")) if university else ""
    if _side_links:
        st.markdown('<div class="label" style="margin-top:18px;">Official pages</div>', unsafe_allow_html=True)
        st.markdown(_side_links, unsafe_allow_html=True)

# ---------- chat ----------
clicked = None
with main:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                st.markdown(f'<span class="tag"><i></i>{html.escape(msg["university"])}</span>',
                            unsafe_allow_html=True)
            st.write(msg["content"])
            if msg["role"] == "assistant" and not_found(msg["content"]):
                _links = link_html(msg["university"], include_scholarship=(msg.get("student_type") != "Self-financed"))
                if _links:
                    st.markdown(
                        '<div class="helpbox"><div class="label" style="margin:0;">Look here instead</div>'
                        + _links + "</div>",
                        unsafe_allow_html=True,
                    )
            if msg.get("cards"):
                show_sources(msg["cards"])

    if not st.session_state.messages:
        if university:
            st.markdown('<div class="label">Try one of these</div>', unsafe_allow_html=True)
            for i, example in enumerate(EXAMPLES):
                if st.button(example, use_container_width=True, key=f"ex_{i}"):
                    clicked = example
        else:
            st.markdown('<div class="helpbox">Pick your university to start asking questions.</div>',
                        unsafe_allow_html=True)

typed = st.chat_input("Ask about exams, attendance, thesis, tuition, scholarship rules...",
                      disabled=university is None)
question = typed or clicked

if question and university:
    if st.session_state.count >= MAX_QUESTIONS:
        st.warning("You've reached the question limit for this session. Refresh the page to continue.")
    else:
        st.session_state.count += 1
        history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
        st.session_state.messages.append({"role": "user", "content": question})
        with main:
            with st.chat_message("user"):
                st.write(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching the regulations..."):
                    answer, cards = ask(question, university, history, student_type)
        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "cards": cards,
             "university": university, "student_type": student_type}
        )
        st.rerun()

st.divider()
st.markdown(
    '<div class="footnote">PolicyPal reads official regulations, which can change. '
    "Always confirm important decisions with your university's international office.</div>",
    unsafe_allow_html=True,
)

# ---------- popup (opens on first visit, or when "Change university" is clicked) ----------
if university is None or change_clicked:
    pick_university()
