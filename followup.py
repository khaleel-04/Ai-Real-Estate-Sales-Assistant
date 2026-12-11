import os
from datetime import datetime, timedelta, timezone

import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
projects = pd.read_csv("data/projects.csv").fillna("")


def get_key(name):
    try:
        import streamlit as st
        return st.secrets[name]
    except Exception:
        return os.getenv(name)


def greeting(language):
    ist_hour = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).hour
    morning = 5 <= ist_hour < 12
    if language == "Hindi":
        return "सुप्रभात" if morning else "स्वागत है"
    if language == "Kannada":
        return "ಶುಭೋದಯ" if morning else "ಸ್ವಾಗತ"
    return "Hi"


def matching_projects(area, budget_lakh, limit=2):
    found = projects[
        (projects["area"] == area) & (projects["price_min_lakh"] <= float(budget_lakh))
    ]
    return found.head(limit)


def draft_message(lead, language="English"):
    client = genai.Client(api_key=get_key("GEMINI_API_KEY"))
    first_name = str(lead["name"]).split()[0]
    matches = matching_projects(lead["area"], lead["budget_lakh"])
    greet = greeting(language)

    if matches.empty:
        project_text = "No project matches this area and budget exactly."
    else:
        project_text = "\n".join(
            f"- {r['project_name']} in {r['area']}: {r['bhk_options']} BHK, "
            f"{r['price_min_lakh']} to {r['price_max_lakh']} lakhs, {r['status']}"
            for _, r in matches.iterrows()
        )

    prompt = f"""Write a short WhatsApp follow-up message from a real estate sales team.

Buyer first name: {first_name}
Looking for: {lead['bhk']} in {lead['area']}, budget about {lead['budget_lakh']} lakhs
Plans to buy: {lead['timeline']}

Projects you may mention (use ONLY these facts):
{project_text}

Rules:
- Write the entire message in {language}.
- For Hindi use Devanagari script, for Kannada use Kannada script. Do not write it in English.
- Start the message exactly with the greeting "{greet}" followed by the buyer's first name
  (write the name in the script of {language}), then a comma.
- Never use Namaste, Namaskara, Assalamu alaikum or any other greeting than the one above.
- Under 70 words, friendly and polite, no pressure.
- Mention only the projects listed above. Never invent prices, offers or availability.
- If no project matches, say the team will share suitable options.
- End with one clear question, such as a good time for a call or a site visit.
- Sign off as "Sales team". No emojis.
Return only the message text."""

    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text.strip()