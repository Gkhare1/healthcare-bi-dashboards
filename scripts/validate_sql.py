"""Load the star schema CSVs into SQLite and run sql/kpi_queries.sql.

    python scripts/validate_sql.py
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
con = sqlite3.connect(":memory:")
for csv in (ROOT / "data").glob("*.csv"):
    pd.read_csv(csv).to_sql(csv.stem, con, index=False)

for i, query in enumerate(q for q in (ROOT / "sql" / "kpi_queries.sql").read_text().split(";") if "SELECT" in q):
    print(f"\n--- query {i + 1} ---")
    print(pd.read_sql_query(query, con).to_string(index=False))
