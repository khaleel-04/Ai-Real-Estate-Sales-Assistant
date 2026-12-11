import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from scoring import LABEL_HIGH, LABEL_LOW, LABEL_MID, score_leads

load_dotenv()
st.set_page_config(page_title="Lead dashboard", page_icon="📋", layout="wide")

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
password = os.getenv("DASHBOARD_PASSWORD")
if not password:
    st.error("Add DASHBOARD_PASSWORD to your .env file, then restart the dashboard.")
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
    width="stretch",
)

# ---------- Trends ----------
left, right = st.columns(2)
with left:
    st.subheader("Leads by area")
    st.bar_chart(df["area"].value_counts())
with right:
    st.subheader("When buyers plan to buy")
    order = ["Within 1 month", "1-3 months", "3-6 months", "Just exploring"]
    st.bar_chart(df["timeline"].value_counts().reindex(order).fillna(0))