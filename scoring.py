import pandas as pd

LABEL_HIGH = "High"
LABEL_MID = "Medium"
LABEL_LOW = "Low"

projects = pd.read_csv("data/projects.csv")
MIN_PRICE = projects.groupby("area")["price_min_lakh"].min().to_dict()

TIMELINE_POINTS = {
    "Within 1 month": 40,
    "1-3 months": 25,
    "3-6 months": 10,
    "Just exploring": 0,
}


def score_lead(row):
    points = 10
    reasons = ["Shared contact details"]

    t = TIMELINE_POINTS.get(row["timeline"], 0)
    points += t
    if t >= 10:
        reasons.append(f"Timeline: {row['timeline']}")

    min_price = MIN_PRICE.get(row["area"])
    if min_price is not None and float(row["budget_lakh"]) >= min_price:
        points += 25
        reasons.append("Budget covers projects in the area")

    questions = [q for q in str(row["questions"]).split(" | ") if q.strip()]
    if len(questions) >= 3:
        points += 15
        reasons.append("Asked several questions")
    elif len(questions) >= 1:
        points += 8
        reasons.append("Asked about projects")

    return points, "; ".join(reasons)


def score_leads(df):
    df = df.copy()
    df["questions"] = df["questions"].fillna("")
    results = df.apply(score_lead, axis=1)
    df["score"] = [r[0] for r in results]
    df["why"] = [r[1] for r in results]
    df["label"] = df["score"].apply(
        lambda s: LABEL_HIGH if s >= 70 else (LABEL_MID if s >= 40 else LABEL_LOW)
    )
    return df