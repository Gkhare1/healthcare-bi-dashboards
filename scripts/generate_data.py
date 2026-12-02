"""Generate a SYNTHETIC star schema for a physician practice finance and
productivity dashboard. Fictional providers, departments and benchmarks.

Fiscal year runs July-June. FY2025 = Jul 2024-Jun 2025, FY2026 = Jul 2025-Jun 2026.
"""
import random
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
random.seed(7)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

# ---------- dim_date ----------
months = pd.date_range("2024-07-01", "2026-06-01", freq="MS")
dim_date = pd.DataFrame({
    "month_key": months.strftime("%Y%m").astype(int),
    "month_start": months.date,
    "month_name": months.strftime("%b %Y"),
    "fiscal_year": [f"FY{d.year + 1 if d.month >= 7 else d.year}" for d in months],
    "fiscal_month": [(d.month - 7) % 12 + 1 for d in months],
})
dim_date["fiscal_quarter"] = "Q" + ((dim_date["fiscal_month"] - 1) // 3 + 1).astype(str)
dim_date["fiscal_year_num"] = dim_date["fiscal_year"].str[2:].astype(int)

# ---------- dim_department (benchmarks are fictional) ----------
depts = [
    # department, specialty, benchmark wRVU per cFTE, wRVU per encounter, payer mix (Medicare, Medicaid, Commercial, Self-pay)
    ("Internal Medicine", "Internal Medicine", 4800, 2.4, (0.42, 0.18, 0.36, 0.04)),
    ("Cardiology", "Cardiology", 9000, 4.0, (0.55, 0.10, 0.32, 0.03)),
    ("Orthopedic Surgery", "Orthopedic Surgery", 8500, 6.5, (0.38, 0.08, 0.50, 0.04)),
    ("Pediatrics", "General Pediatrics", 5000, 2.1, (0.00, 0.48, 0.48, 0.04)),
    ("Psychiatry", "Psychiatry", 4200, 2.8, (0.22, 0.30, 0.40, 0.08)),
    ("Radiology", "Diagnostic Radiology", 7600, 1.6, (0.40, 0.15, 0.42, 0.03)),
]
dim_department = pd.DataFrame([
    {"department_key": i + 1, "department": d[0], "specialty": d[1], "benchmark_wrvu_per_cfte": d[2]}
    for i, d in enumerate(depts)
])

# ---------- dim_payer ----------
payers = [("Medicare", "Government", 0.38), ("Medicaid", "Government", 0.24),
          ("Commercial", "Commercial", 0.52), ("Self-pay", "Self-pay", 0.10)]
dim_payer = pd.DataFrame([{"payer_key": i + 1, "payer_name": p[0], "payer_group": p[1]} for i, p in enumerate(payers)])

# ---------- dim_provider ----------
FIRST = ["Ava", "Liam", "Maya", "Noah", "Priya", "Ethan", "Sofia", "Arjun", "Grace", "Lucas",
         "Mei", "Omar", "Elena", "Daniel", "Aisha", "Ryan", "Nora", "Kenji", "Leah", "Mateo"]
LAST = ["Patel", "Nguyen", "Garcia", "Kim", "Johnson", "Shah", "Lopez", "Chen", "Brown", "Rivera",
        "Singh", "Martinez", "Wong", "Davis", "Khan", "Lee", "Torres", "Clark", "Ali", "Moore"]
providers = []
for pid in range(1, 121):
    dk = int(rng.integers(1, len(depts) + 1))
    start = months[0] if rng.random() > 0.15 else months[int(rng.integers(6, 18))]
    end = months[-1] if rng.random() > 0.08 else months[int(rng.integers(12, 23))]
    if end <= start:
        end = months[-1]
    providers.append({
        "provider_key": pid,
        "provider_name": f"Dr. {random.choice(FIRST)} {random.choice(LAST)}",
        "department_key": dk,
        "hire_date": start.date(),
        "term_date": None if end == months[-1] else end.date(),
        "_cfte": float(rng.choice([0.4, 0.5, 0.6, 0.8, 1.0], p=[0.1, 0.15, 0.2, 0.25, 0.3])),
        "_perf": float(np.clip(rng.normal(1.0, 0.16), 0.6, 1.45)),
        "_end": end,
    })
dim_provider = pd.DataFrame(providers)

# ---------- facts ----------
seasonal = {7: 0.92, 8: 0.95, 9: 1.0, 10: 1.05, 11: 0.98, 12: 0.90, 1: 1.0, 2: 1.0, 3: 1.06, 4: 1.03, 5: 1.02, 6: 0.97}
activity, fte = [], []
for p in providers:
    d = depts[p["department_key"] - 1]
    for m in months:
        if m < pd.Timestamp(p["hire_date"]) or m > p["_end"]:
            continue
        growth = 1.04 if m >= pd.Timestamp("2025-07-01") else 1.0
        wrvu_total = d[2] / 12 * p["_cfte"] * p["_perf"] * seasonal[m.month] * growth * rng.normal(1, 0.05)
        fte.append({"month_key": int(m.strftime("%Y%m")), "provider_key": p["provider_key"], "clinical_fte": p["_cfte"]})
        for pk, share in enumerate(d[4], start=1):
            if share == 0:
                continue
            w = wrvu_total * share
            charges = w * 182.0
            activity.append({
                "month_key": int(m.strftime("%Y%m")), "provider_key": p["provider_key"], "payer_key": pk,
                "wrvu": round(w, 2), "encounters": int(round(w / d[3])),
                "charges": round(charges, 2), "collections": round(charges * payers[pk - 1][2] * rng.normal(1, 0.03), 2),
            })
fact_activity = pd.DataFrame(activity)
fact_fte = pd.DataFrame(fte)

# Budget: FY2025 actuals by department-month x 1.06 for FY2026 (a stretch target); FY2025 budget = actual x 1.01
act = fact_activity.merge(dim_provider[["provider_key", "department_key"]]).groupby(["department_key", "month_key"])[["wrvu", "collections"]].sum().reset_index()
act["month"] = pd.to_datetime(act["month_key"].astype(str), format="%Y%m")
budget = []
for _, r in act[act["month"] < "2025-07-01"].iterrows():
    for offset, factor in [(0, 1.01), (12, 1.06)]:
        mk = int((r["month"] + pd.DateOffset(months=offset)).strftime("%Y%m"))
        budget.append({"month_key": mk, "department_key": int(r["department_key"]),
                       "budget_wrvu": round(r["wrvu"] * factor, 0), "budget_collections": round(r["collections"] * factor, 0)})
fact_budget = pd.DataFrame(budget)

dim_date.to_csv(OUT / "dim_date.csv", index=False)
dim_department.to_csv(OUT / "dim_department.csv", index=False)
dim_payer.to_csv(OUT / "dim_payer.csv", index=False)
dim_provider.drop(columns=["_cfte", "_perf", "_end"]).to_csv(OUT / "dim_provider.csv", index=False)
fact_activity.to_csv(OUT / "fact_provider_activity.csv", index=False)
fact_fte.to_csv(OUT / "fact_provider_fte.csv", index=False)
fact_budget.to_csv(OUT / "fact_department_budget.csv", index=False)
# Flat extracts for Tableau (one per grain, so measures never double-count)
TAB = OUT / "tableau"
TAB.mkdir(exist_ok=True)
prov = dim_provider.drop(columns=["_cfte", "_perf", "_end"]).merge(dim_department)
month_act = fact_activity.groupby(["month_key", "provider_key"])[["wrvu", "encounters", "charges", "collections"]].sum().reset_index()
productivity = fact_fte.merge(month_act, how="left").merge(prov).merge(dim_date)
productivity.to_csv(TAB / "provider_month_productivity.csv", index=False)
fact_activity.merge(prov).merge(dim_payer).merge(dim_date).to_csv(TAB / "provider_month_payer.csv", index=False)
fact_budget.merge(dim_department).merge(dim_date).to_csv(TAB / "department_month_budget.csv", index=False)

print({n: len(df) for n, df in [("dim_provider", dim_provider), ("fact_provider_activity", fact_activity),
                                ("fact_provider_fte", fact_fte), ("fact_department_budget", fact_budget)]})
