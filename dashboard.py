import os
from urllib.parse import quote

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from followup import draft_message
from scoring import LABEL_HIGH, LABEL_LOW, LABEL_MID, score_leads

load_dotenv()
st.set_page_config(page_title="Lead dashboard", page_icon="📋", layout="wide")


def get_key(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name)


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Figtree:wght@400;500;600&display=swap');
html, body, .stApp { font-family: 'Figtree', 'Segoe UI', sans-serif; }
h1, h2, h3 { font-family: 'Bricolage Grotesque', 'Segoe UI', sans-serif; color: #123B31; letter-spacing: -0.02em; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stMetricValue"] { color: #123B31; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Password gate ----------
password = get_key("DASHBOARD_PASSWORD")
if not password:
    st.error("Add DASHBOARD_PASSWORD to your secrets, then restart the dashboard.")
    st.stop()

if not st.session_state.get("ok"):
    st.title("Lead dashboard")
    entered = st.text_input("Password", type="password")
    if st.button("Open dashboard"):
        if entered == password:
            st.session_state["ok"] = True
            st.rerun()
        else:
            st.error("Wrong password. Try again.")
    st.stop()

# ---------- Load data ----------
if os.path.exists("data/leads.csv"):
    df = pd.read_csv("data/leads.csv")
    demo = False
else:
    df = pd.read_csv("data/demo_leads.csv")
    demo = True

df = score_leads(df)

st.title("Who to call first")
if demo:
    st.info("Showing demo data. Real leads appear here after buyers use the request form.")

# ---------- Summary ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total leads", len(df))
c2.metric("High priority", int((df["label"] == LABEL_HIGH).sum()))
c3.metric("Medium priority", int((df["label"] == LABEL_MID).sum()))
c4.metric("Average budget", f"₹{df['budget_lakh'].mean():.0f} lakh")

# ---------- Call list ----------
st.subheader("Call list")
choice = st.radio("Show", ["All", LABEL_HIGH, LABEL_MID, LABEL_LOW], horizontal=True)
view = df if choice == "All" else df[df["label"] == choice]
view = view.sort_values("score", ascending=False)
view = view.rename(columns={"label": "priority", "why": "reason"})
st.dataframe(
    view[["priority", "score", "name", "phone", "area", "bhk", "budget_lakh", "timeline", "reason"]],
    hide_index=True,
)


# ---------- Follow-up message ----------
st.subheader("Write a follow-up message")
if view.empty:
    st.write("No leads in this group yet.")
else:
    pick, lang = st.columns([3, 1])
    with pick:
        idx = st.selectbox(
            "Lead",
            list(view.index),
            format_func=lambda i: f"{view.loc[i, 'name']}  |  {view.loc[i, 'area']}  |  {view.loc[i, 'priority']} priority",
        )
    with lang:
        language = st.selectbox("Language", ["English", "Hindi", "Kannada"])

    lead = view.loc[idx]
    drafts = st.session_state.setdefault("drafts", {})
    draft_key = f"{idx}-{language}"

    if st.button(f"Write message in {language}"):
        with st.spinner(f"Writing the message in {language}..."):
            try:
                drafts[draft_key] = draft_message(lead, language)
            except Exception as e:
                st.error("Could not write the message.")
                st.caption(f"{type(e).__name__}: {str(e)[:200]}")

    if draft_key in drafts:
        text = st.text_area(
            f"Message in {language} (you can edit it)",
            drafts[draft_key],
            height=170,
            key=f"text-{draft_key}",
        )
        digits = "".join(ch for ch in str(lead["phone"]) if ch.isdigit())[-10:]
        st.link_button("Open in WhatsApp", f"https://wa.me/91{digits}?text={quote(text)}")
    else:
        st.caption(f"Click the button to write the message in {language}.")



# ---------- Trends ----------
import altair as alt

left, right = st.columns(2)
with left:
    st.subheader("Leads by area")
    st.bar_chart(df["area"].value_counts(), color="#2F7D5B")
with right:
    st.subheader("When buyers plan to buy")
    order = ["Within 1 month", "1-3 months", "3-6 months", "Just exploring"]
    counts = df["timeline"].value_counts().reindex(order).fillna(0).reset_index()
    counts.columns = ["timeline", "leads"]
    chart = (
        alt.Chart(counts)
        .mark_bar(color="#2F7D5B")
        .encode(
            x=alt.X("timeline:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("leads:Q", title=None),
        )
    )
    st.altair_chart(chart)