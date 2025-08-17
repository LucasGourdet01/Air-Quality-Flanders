import pandas as pd
import sqlite3
from pathlib import Path

EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(exist_ok=True)
DB_PATH = "air_quality.db"

def export_table(table_name, filename=None):
    if not filename:
        filename = f"{table_name}.csv"
    out_path = EXPORT_DIR / filename

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
        df.to_csv(out_path, index=False)
        print(f"✅ Exported {table_name} → {out_path}")

def main():
    export_table("fact_city_pollution")
    export_table("dim_station")
    export_table("dim_city")
    export_table("dim_date")  # optional

if __name__ == "__main__":
    main()