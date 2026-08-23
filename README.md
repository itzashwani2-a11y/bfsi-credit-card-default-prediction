# Credit Card Default Prediction & Risk Segmentation

> **Portfolio project — synthetic data.** Cardholder data is generated
> (`src/01_generate_data.py`) with correlations tuned to mirror
> well-documented real-world credit risk patterns (utilization and
> past-due history driving default). No real bank data is used.

Analysis of **15,000 credit card holders** to identify which behavioral
signals actually predict next-month default, and where a bank should
intervene before it happens.

**Stack:** SQL (SQLite) · Python · pandas · scikit-learn (Logistic Regression) · matplotlib

---

## Headline

| Metric | Value |
|---|---|
| Total customers | 15,000 |
| Defaults | 3,988 (**26.6%**) |
| Avg. utilization | 39.9% |
| Avg. credit limit | ₹16,357 |

---

## Findings

### 1. Utilization is the clearest early-warning signal

![utilization](outputs/figures/01_utilization_band.png)

Default rate rises from **9.0%** at low utilization (0–30%) to **78.2%**
at 85–100% utilization — an **8.7x** spread. The jump from the 30–60%
band (27.3%) to 60–85% (57.7%) is where risk accelerates fastest, which
is the natural trigger point for intervention.

### 2. Past-due history is the single strongest predictor

![past due](outputs/figures/02_past_due_bucket.png)

Customers with 4+ months of past-due history default **74.2%** of the
time, vs **8.3%** for customers with none. This matches the logistic
regression, where `months_past_due_history` (coefficient 0.73) is the
second-strongest driver after utilization (0.87).

### 3. Employment status matters, but less than behavior

![employment](outputs/figures/03_employment_type.png)

Unemployed customers default at **44.5%**, roughly double Salaried
(25.2%) and Self-Employed (24.6%). Notably, Salaried and Self-Employed
are nearly identical — employment *type* matters far less than
utilization or payment history once those are known.

### 4. Income band shows a real but modest gradient

Default rate runs from 21.8% (High income) to 34.2% (Low income) — a
real effect, but smaller than the behavioral signals above, and the
model still ranks `income` below utilization, past-due history, and
even employment type in importance.

---

## Model

Logistic regression on employment type, age, income, credit limit,
utilization, payment history, and late-payment count; 25% held-out test set.

| Metric | Value |
|---|---|
| Accuracy | 80.3% |
| F1-score | 0.560 |
| ROC-AUC | 0.832 |
| Baseline default rate | 26.6% |

Top drivers by standardized coefficient: `current_utilization_pct`
(0.87), `months_past_due_history` (0.73), employment type, then
`num_late_payments_12m` (0.33) — consistent with the raw SQL cross-tabs.

---

## Business recommendation

1. **Auto-flag accounts crossing 60% utilization for proactive outreach**
   — that is where default rate more than doubles (27.3% → 57.7%), well
   before the account reaches delinquency.
2. **Use past-due history, not just current status, in limit decisions.**
   A customer with any past-due history is 3.5x more likely to default
   than one with none — this argues for a rolling look-back window in
   credit-limit review, not just current-month standing.
3. **Deprioritize employment type as a standalone underwriting factor**
   once utilization and payment history are available — it adds far less
   separating power and risks penalizing self-employed applicants
   unfairly relative to their actual repayment behavior.

---

## Repository

```
bfsi-credit-card-default-prediction/
├── src/
│   ├── 01_generate_data.py
│   ├── 02_sql_analysis.py
│   ├── 03_model.py
│   └── 04_charts.py
├── sql/analysis.sql
├── outputs/{tables,figures}/
└── data/{raw,processed}/
```

### Reproduce
```bash
pip install -r requirements.txt
python src/01_generate_data.py
python src/02_sql_analysis.py
python src/03_model.py
python src/04_charts.py
```

## Limitations
Synthetic data — effect *shapes* mirror real credit-risk literature, but
exact percentages are not from a live portfolio.
