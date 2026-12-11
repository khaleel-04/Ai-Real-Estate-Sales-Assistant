# AI Real Estate Sales Assistant

A sales assistant for real estate sellers. Buyers describe the home they want and get matching projects. The sales team sees who to call first and gets a ready follow-up message for each lead.

**Live chat app:** https://ai-real-estate-sales-assistant-m823k8sd2grbwkg76jtcmk.streamlit.app/

**Owner dashboard (demo data, password protected):** https://ai-real-estate-sales-assistant-t6hrrhbfmakjf9emzgkeiu.streamlit.app/ (password available on request)

> This is an independent portfolio project. It runs on **sample projects and demo leads**, not on real properties or real customers.

## Screenshots

![Home](screenshots/home.png)
![Chat](screenshots/chat.png)
![Dashboard](screenshots/dashboard.png)
![Charts](screenshots/charts.png)

## What it does

1. **Project chatbot (RAG):** answers questions using only the project details, and says so when it does not have the information.
2. **Lead capture:** a call-back form collects budget, home type, area and buying timeline, with consent.
3. **Lead scoring:** every lead is rated High, Medium or Low, with a plain-language reason.
4. **Owner dashboard:** a call list sorted by priority, leads by area, and buying timelines.
5. **Follow-up messages:** a WhatsApp message in English, Hindi or Kannada for each lead, based only on projects that match the lead's area, home type and budget.

## How it works

- Project details are converted into embeddings and stored in a Chroma vector database.
- A buyer's question is matched to the closest projects, and a Gemini model writes the answer from those projects only.
- Lead scoring is rule-based (timeline, budget fit, questions asked), so the sales team can see why a lead is ranked high. With real conversion data, it could be replaced by a trained model.
- Follow-up messages use fixed greetings and facts from the project data, so the model cannot invent prices or offers.

## Tech stack

Python, Streamlit, ChromaDB, Google Gemini API, Pandas

## Run locally

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GEMINI_API_KEY=your-key
DASHBOARD_PASSWORD=your-password
```

Then:

```bash
python ingest.py
streamlit run app.py
streamlit run dashboard.py
```

The first run downloads a small embedding model.

## Project structure

```
app.py          Chat app with lead form
dashboard.py    Owner dashboard (password protected)
rag_chat.py     Retrieval and answer generation
ingest.py       Builds the vector database from data/projects.csv
scoring.py      Rule-based lead scoring
followup.py     Follow-up message writer
data/           Sample projects and demo leads
```

## Limitations

- Sample data only. Prices and availability must always be confirmed with the seller.
- On the free cloud tier, submitted leads are not stored permanently. A production version needs a database.
- The free Gemini tier has rate limits.
- Hindi and Kannada messages are written by an AI model and should be checked by a person before sending.

## Next steps

- Load real project details from a seller's own listings
- Store leads in a database
- Train the scoring model on real conversion data

---

Built by [Mohammed Khaleel Khan](https://github.com/khaleel-04)
