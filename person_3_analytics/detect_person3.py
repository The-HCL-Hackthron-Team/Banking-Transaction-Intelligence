"""Person 3: R02 (rapid transactions), R04 (distant locations), alert consolidation.
Run from anywhere; keep this file inside person_3_analytics/."""
from math import radians, sin, cos, asin, sqrt
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "output"
R02_WINDOW = pd.Timedelta(minutes=10)
R04_WINDOW = pd.Timedelta(minutes=30)
R04_KM = 100
COLS = ["transaction_id", "account_id", "transaction_amount",
        "detection_rule", "risk_category", "reason"]

# Approximate city-centre coordinates (lat, lon). Add any city found in your data.
COORDS = {
    "bengaluru": (12.9716, 77.5946), "bangalore": (12.9716, 77.5946),
    "mysuru": (12.2958, 76.6394), "mysore": (12.2958, 76.6394),
    "mangaluru": (12.9141, 74.8560), "hubballi": (15.3647, 75.1240),
    "hosur": (12.7409, 77.8253), "chennai": (13.0827, 80.2707),
    "hyderabad": (17.3850, 78.4867), "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567), "delhi": (28.6139, 77.2090),
    "kolkata": (22.5726, 88.3639), "ahmedabad": (23.0225, 72.5714),
}

def km(a, b):
    """Haversine distance in km."""
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))

def alert(row, rule, risk, reason):
    return {**{c: row[c] for c in COLS[:3]}, "detection_rule": rule,
            "risk_category": risk, "reason": reason}

df = pd.read_csv(OUT / "cleaned_transactions.csv",
                 dtype={"transaction_id": str, "account_id": str})
df["transaction_timestamp"] = pd.to_datetime(df["transaction_timestamp"], errors="coerce")
df = df.dropna(subset=["transaction_timestamp"])
df = df.sort_values(["account_id", "transaction_timestamp", "transaction_id"])

alerts, unknown, skipped = [], set(), 0
for _, group in df.groupby("account_id"):
    prev = None
    for _, row in group.iterrows():
        if prev is not None:
            gap = row["transaction_timestamp"] - prev["transaction_timestamp"]
            if gap <= R02_WINDOW:
                alerts.append(alert(row, "R02", "Medium",
                    "Multiple transactions within 10 minutes; requires investigation"))
            if gap <= R04_WINDOW:
                places = [str(r["transaction_location"]).strip().lower() for r in (prev, row)]
                missing = [p for p in places if p not in COORDS]
                if missing:
                    unknown.update(missing)
                    skipped += 1
                else:
                    dist = km(COORDS[places[0]], COORDS[places[1]])
                    if dist > R04_KM:
                        alerts.append(alert(row, "R04", "High",
                            f"{dist:.0f} km apart within 30 minutes; requires investigation"))
        prev = row

p3 = pd.DataFrame(alerts, columns=COLS)
p3.to_csv(OUT / "suspicious_person3.csv", index=False)
print(p3["detection_rule"].value_counts().to_string() if len(p3) else "No alerts")
if skipped:
    print(f"R04 not evaluated for {skipped} pairs. Unknown locations: {sorted(unknown)}")

files = [OUT / f"suspicious_person{i}.csv" for i in (1, 2, 3)]
missing_files = [f.name for f in files if not f.exists()]
if missing_files:
    print("Consolidated report skipped, waiting for:", ", ".join(missing_files))
else:
    parts = [pd.read_csv(f, dtype={"transaction_id": str, "account_id": str})[COLS] for f in files]
    report = pd.concat(parts, ignore_index=True).drop_duplicates(["transaction_id", "detection_rule"])
    report.to_csv(OUT / "suspicious_report.csv", index=False)
    print(f"suspicious_report.csv: {len(report)} alerts, "
          f"{report['transaction_id'].nunique()} unique transactions")
