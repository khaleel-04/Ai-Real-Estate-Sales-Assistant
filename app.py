import html
import os
from datetime import datetime

import pandas as pd
import streamlit as st

from rag_chat import answer

st.set_page_config(page_title="Find your home in Bengaluru", page_icon="🏡", layout="centered")

LEADS_FILE = "data/leads.csv"
projects = pd.read_csv("data/projects.csv").fillna("")
areas = sorted(projects["area"].unique().tolist())

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Figtree:wght@400;500;600&display=swap');

:root {
  --ink: #123B31;
  --leaf: #2F7D5B;
  --mist: #F2F5F1;
  --marigold: #E3A72F;
  --text: #22302B;
  --muted: #5A6A63;
  --line: #D5DFD8;
}

html, body, .stApp, [data-testid="stMarkdownContainer"] {
  font-family: 'Figtree', 'Segoe UI', sans-serif;
  color: var(--text);
}
.stApp { background: var(--mist); }
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 820px; padding-top: 2.4rem; padding-bottom: 5rem; }

h1, h2, h3, .proj b {
  font-family: 'Bricolage Grotesque', 'Segoe UI', sans-serif;
  color: var(--ink);
  letter-spacing: -0.02em;
}

/* Hero */
.hero h1 { font-size: 2.7rem; line-height: 1.08; margin: 0 0 0.7rem; font-weight: 700; }
.hero p { font-size: 1.1rem; line-height: 1.55; max-width: 34rem; color: var(--muted); margin: 0 0 0.5rem; }
.hero .note { font-size: 0.88rem; color: #7A8A83; }

/* Chat as rows, not bubbles */
[data-testid="stChatMessage"] {
  background: transparent;
  border-bottom: 1px solid var(--line);
  border-radius: 0;
  padding: 1.1rem 0.2rem;
}
[data-testid="stChatInput"] { border-radius: 14px; }

/* Example question chips */
.stButton > button {
  border: 1px solid var(--ink);
  background: transparent;
  color: var(--ink);
  border-radius: 999px;
  font-weight: 500;
  transition: background 0.15s, color 0.15s;
}
.stButton > button:hover { background: var(--ink); color: #fff; border-color: var(--ink); }

/* Lead form */
[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid var(--line); }
[data-testid="stSidebar"] h2 { font-size: 1.35rem; margin-bottom: 0.2rem; }
[data-testid="stFormSubmitButton"] button {
  background: var(--marigold);
  border: 1px solid var(--marigold);
  color: #2A1E00;
  font-weight: 600;
  border-radius: 10px;
  width: 100%;
}
[data-testid="stFormSubmitButton"] button:hover { background: #CF931C; border-color: #CF931C; color: #1F1600; }

/* Project list */
.proj { display: flex; justify-content: space-between; gap: 1rem; padding: 0.9rem 0; border-bottom: 1px solid var(--line); }
.proj b { font-size: 1.08rem; }
.proj .meta { color: var(--muted); font-size: 0.93rem; margin-top: 0.15rem; }
.proj .price { text-align: right; white-space: nowrap; font-weight: 600; color: var(--ink); }
.pill { display: inline-block; margin-top: 0.35rem; padding: 0.08rem 0.65rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600; }
.pill.ready { background: #DCEFE4; color: #1D5B40; }
.pill.build { background: #FBEBC6; color: #6B4A00; }

@media (max-width: 640px) {
  .hero h1 { font-size: 2.05rem; }
  .proj { flex-direction: column; gap: 0.3rem; }
  .proj .price { text-align: left; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def money(lakh):
    lakh = float(lakh)
    if lakh >= 100:
        cr = f"{lakh / 100:.2f}".rstrip("0").rstrip(".")
        return f"₹{cr} cr"
    return f"₹{int(lakh)} lakh"


def configs(value):
    value = str(value)
    return "Plots" if value == "plot" else value.replace(";", ", ") + " BHK"


# ---------- Hero ----------
st.markdown(
    """
<div class="hero">
  <h1>Describe the home you want.</h1>
  <p>Ask in plain words: area, bedrooms, budget, amenities. You get matching projects
  and can request a call back from the sales team.</p>
  <span class="note">Demo with sample projects.</span>
</div>
""",
    unsafe_allow_html=True,
)
st.write("")

# ---------- Chat ----------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello. What kind of home are you looking for? Tell me the area, number of bedrooms, budget or amenities.",
        }
    ]

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🏡" if m["role"] == "assistant" else "🙂"):
        st.markdown(m["content"])

clicked = None
if len(st.session_state.messages) == 1:
    st.caption("Try one of these")
    examples = [
        "3 BHK in Hebbal",
        "Ready to move with a swimming pool",
        "Plots near the airport",
    ]
    cols = st.columns(len(examples))
    for col, text in zip(cols, examples):
        if col.button(text, width="stretch"):
            clicked = text

typed = st.chat_input("Describe what you want, e.g. 2 BHK near Whitefield under 1.5 crore")
q = typed or clicked

if q:
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user", avatar="🙂"):
        st.markdown(q)
    with st.chat_message("assistant", avatar="🏡"):
        with st.spinner("Finding matching projects..."):
            try:
                reply = answer(q)
            except Exception:
                reply = "The assistant is busy right now. Please send your question again in a minute."
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

# ---------- Project list ----------
st.write("")
with st.expander(f"Browse all projects ({len(projects)})"):
    rows = ""
    for _, p in projects.iterrows():
        status = str(p["status"])
        pill = "ready" if status != "Under construction" else "build"
        rows += f"""
<div class="proj">
  <div>
    <b>{html.escape(str(p['project_name']))}</b>
    <div class="meta">{html.escape(str(p['area']))} &nbsp;|&nbsp; {html.escape(configs(p['bhk_options']))}</div>
    <span class="pill {pill}">{html.escape(status)}</span>
  </div>
  <div class="price">{money(p['price_min_lakh'])} to {money(p['price_max_lakh'])}</div>
</div>"""
    st.markdown(rows, unsafe_allow_html=True)

# ---------- Lead form ----------
with st.sidebar:
    st.header("Talk to the sales team")
    st.caption("Share your details and we will call you back.")
    with st.form("lead_form", clear_on_submit=True):
        name = st.text_input("Your name")
        phone = st.text_input("Phone number (10 digits)")
        budget = st.number_input("Budget (in lakhs)", min_value=10, max_value=2000, value=100, step=10)
        bhk = st.selectbox("Home type", ["1 BHK", "2 BHK", "3 BHK", "4 BHK", "Plot"])
        area = st.selectbox("Preferred area", areas)
        timeline = st.selectbox(
            "When do you plan to buy?",
            ["Within 1 month", "1-3 months", "3-6 months", "Just exploring"],
        )
        consent = st.checkbox("I agree to be contacted about these projects")
        submitted = st.form_submit_button("Request a call back")

    if submitted:
        digits = "".join(ch for ch in phone if ch.isdigit())
        if not name.strip():
            st.error("Enter your name.")
        elif len(digits) != 10:
            st.error("Enter a 10-digit phone number.")
        elif not consent:
            st.error("Tick the consent box so we can contact you.")
        else:
            questions = " | ".join(
                m["content"] for m in st.session_state.messages if m["role"] == "user"
            )
            row = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "name": name.strip(),
                "phone": digits,
                "budget_lakh": budget,
                "bhk": bhk,
                "area": area,
                "timeline": timeline,
                "questions": questions,
            }
            os.makedirs("data", exist_ok=True)
            pd.DataFrame([row]).to_csv(
                LEADS_FILE, mode="a", header=not os.path.exists(LEADS_FILE), index=False
            )
            st.success("Request received. The sales team will call you soon.")