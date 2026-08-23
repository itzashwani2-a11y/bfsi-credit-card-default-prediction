import json
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "tables"
CATEGORICAL = ["employment_type"]
NUMERIC = ["age", "income", "credit_limit", "current_utilization_pct",
           "avg_monthly_payment", "months_past_due_history", "num_late_payments_12m"]

def main():
    df = pd.read_csv(ROOT / "data" / "raw" / "credit_card_holders.csv")
    X = df[CATEGORICAL + NUMERIC]
    y = df["defaulted_next_month"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC),
    ])
    clf = Pipeline([("prep", pre), ("model", LogisticRegression(max_iter=1000))])
    clf.fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    proba = clf.predict_proba(X_te)[:, 1]

    metrics = {
        "accuracy": round(accuracy_score(y_te, pred), 4),
        "f1_score": round(f1_score(y_te, pred), 4),
        "roc_auc": round(roc_auc_score(y_te, proba), 4),
        "baseline_default_rate": round(y.mean(), 4),
    }
    print(metrics)

    names = list(clf.named_steps["prep"].named_transformers_["cat"].get_feature_names_out(CATEGORICAL)) + NUMERIC
    coefs = clf.named_steps["model"].coef_[0]
    imp = (pd.DataFrame({"feature": names, "coefficient": coefs})
           .assign(abs_c=lambda d: d.coefficient.abs()).sort_values("abs_c", ascending=False)
           .head(8).drop(columns="abs_c"))
    imp["coefficient"] = imp["coefficient"].round(3)
    imp.to_csv(OUT / "model_top_drivers.csv", index=False)
    print(imp.to_string(index=False))
    (OUT / "model_metrics.json").write_text(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
