import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = "air_quality.db"
SQL_PATH = Path("sql")

def run_query(filename: str, params: dict = None) -> pd.DataFrame:
    """Load SQL file and execute it with optional parameters."""
    sql_file = SQL_PATH / filename
    if not sql_file.exists():
        raise FileNotFoundError(f"SQL file not found: {filename}")

    with open(sql_file, "r") as f:
        query = f.read()

    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def main():
    # 1. Top 10 most polluted cities
    print("📌 Top 10 Most Polluted Cities:\n")
    df_top10 = run_query("top_10_polluted_cities.sql")
    print(df_top10.to_string(index=False))
    print("\n" + "-"*60 + "\n")

    # 2. Hourly pollution view for a given city
    target_city = "Antwerpen"
    print(f"📊 Hourly Pollution View for City: {target_city}\n")
    df_hourly = run_query("hourly_pollution_by_city.sql", {"city": target_city})
    print(df_hourly.to_string(index=False))
    print("\n" + "-"*60 + "\n")

    # 3. Station coverage by city
    print("🛰 Station Coverage by City:\n")
    df_stations = run_query("station_coverage_by_city.sql")
    print(df_stations.to_string(index=False))

if __name__ == "__main__":
    main()