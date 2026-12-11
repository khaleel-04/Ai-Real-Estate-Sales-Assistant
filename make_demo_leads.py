import random
import pandas as pd

random.seed(7)
areas = pd.read_csv("data/projects.csv")["area"].unique().tolist()
timelines = ["Within 1 month", "1-3 months", "3-6 months", "Just exploring"]
bhks = ["1 BHK", "2 BHK", "3 BHK", "4 BHK", "Plot"]
samples = [
    "3 BHK in Hebbal",
    "Ready to move with a swimming pool",
    "Plots near the airport",
    "affordable 2 BHK near IT parks",
    "Do you have a project in Mumbai?",
]

rows = []
for i in range(1, 31):
    rows.append({
        "time": f"2026-12-{random.randint(1, 10):02d} {random.randint(9, 20):02d}:{random.choice(['00', '15', '30', '45'])}",
        "name": f"Demo Buyer {i}",
        "phone": f"90000{i:05d}",
        "budget_lakh": random.randrange(50, 400, 10),
        "bhk": random.choice(bhks),
        "area": random.choice(areas),
        "timeline": random.choice(timelines),
        "questions": " | ".join(random.sample(samples, random.randint(0, 4))),
    })

pd.DataFrame(rows).to_csv("data/demo_leads.csv", index=False)
print("Created data/demo_leads.csv with", len(rows), "demo leads")