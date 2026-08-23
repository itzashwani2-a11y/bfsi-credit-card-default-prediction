"""
01_generate_data.py
--------------------
Synthetic credit card holder dataset.

PORTFOLIO / DEMO project. Data is generated, not real bank data - the
correlations (utilization + past-due history driving default) mirror
well-documented real-world credit risk patterns.
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(7)
N = 15000

employment_type = rng.choice(["Salaried", "Self-Employed", "Unemployed"], size=N, p=[0.62, 0.30, 0.08])
age = np.clip(rng.normal(38, 11, N), 21, 70).round(0).astype(int)

income = np.where(
    employment_type == "Unemployed",
    np.clip(rng.normal(15000, 5000, N), 3000, None),
    np.clip(rng.gamma(3.2, 15000, N), 8000, 400000),
).round(0)

credit_limit = np.clip(income * rng.uniform(0.15, 0.5, N), 10000, 800000).round(0)
current_utilization_pct = np.clip(rng.beta(2, 3, N) * 100, 0, 100).round(1)
avg_monthly_payment = np.clip(
    credit_limit * current_utilization_pct / 100 * rng.uniform(0.03, 0.25, N), 200, None
).round(0)
months_past_due_history = np.clip(
    rng.poisson(0.4 + current_utilization_pct / 40, N), 0, 24
)
num_late_payments_12m = np.clip(
    rng.poisson(0.2 + months_past_due_history * 0.35), 0, 12
)

logit = (
    -4.0
    + 0.045 * current_utilization_pct
    + 0.55 * months_past_due_history
    + 0.35 * num_late_payments_12m
    + 1.1 * (employment_type == "Unemployed")
    - 0.000006 * income
)
p_default = 1 / (1 + np.exp(-logit))
defaulted_next_month = (rng.random(N) < p_default).astype(int)

df = pd.DataFrame({
    "customer_id": [f"CC{200000+i}" for i in range(N)],
    "age": age,
    "employment_type": employment_type,
    "income": income,
    "credit_limit": credit_limit,
    "current_utilization_pct": current_utilization_pct,
    "avg_monthly_payment": avg_monthly_payment,
    "months_past_due_history": months_past_due_history,
    "num_late_payments_12m": num_late_payments_12m,
    "defaulted_next_month": defaulted_next_month,
})

df.to_csv(RAW / "credit_card_holders.csv", index=False)
print(f"generated {len(df):,} rows -> {RAW/'credit_card_holders.csv'}")
print(df["defaulted_next_month"].value_counts(normalize=True).round(3))
