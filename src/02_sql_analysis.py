import sqlite3, re
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "cards.db"
SQL_FILE = ROOT / "sql" / "analysis.sql"
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)
DB.parent.mkdir(parents=True, exist_ok=True)

NAMES = {1: "q1_headline", 2: "q2_utilization_band", 3: "q3_past_due_bucket",
         4: "q4_income_band", 5: "q5_employment_ranking"}

def main():
    df = pd.read_csv(ROOT / "data" / "raw" / "credit_card_holders.csv")
    con = sqlite3.connect(DB)
    df.to_sql("customers", con, if_exists="replace", index=False)
    con.commit()
    stmts = [s.strip() for s in re.sub(r"--[^\n]*", "", SQL_FILE.read_text()).split(";") if s.strip()]
    for i, stmt in enumerate(stmts, start=1):
        name = NAMES.get(i, f"q{i}")
        res = pd.read_sql_query(stmt, con)
        res.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n{name} ({len(res)} rows)\n{res.to_string(index=False)}")
    con.close()

if __name__ == "__main__":
    main()
