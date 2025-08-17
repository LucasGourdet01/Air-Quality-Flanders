import sqlite3
import pandas as pd

DB_PATH = "air_quality.db"

# === Create dim_city based on distinct cities in dim_station ===
def create_dim_city():
    conn = sqlite3.connect(DB_PATH)
    df_cities = pd.read_sql("SELECT DISTINCT city FROM dim_station WHERE city IS NOT NULL", conn)

    df_cities = df_cities.dropna().drop_duplicates().sort_values("city").reset_index(drop=True)
    df_cities.insert(0, "city_id", df_cities.index + 1)  # Assign a city_id

    df_cities.to_sql("dim_city", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✅ Created dim_city with {len(df_cities)} cities.")

# === Build fact_city_pollution ===
def create_fact_city_pollution():
    conn = sqlite3.connect(DB_PATH)

    # Join station -> city, then aggregate measurement data
    query = """
    SELECT
        s.city,
        strftime('%Y-%m-%d', m.timestamp) AS date,
        strftime('%H', m.timestamp) AS hour,
        m.parameter_id,
        COUNT(DISTINCT m.station_id) as num_stations,
        AVG(m.value) as avg_value
    FROM fact_pollution_measurement m
    JOIN dim_station s ON m.station_id = s.station_id
    WHERE s.city IN 
(
    "Aarschot",
    "Antwerpen",
    "Berendrecht",
    "Beveren",
    "Bonheiden",
    "Borgerhout",
    "Boom",
    "Deurne",
    "Destelbergen",
    "Dessel",
    "Doel",
    "Dudzele",
    "Evergem",
    "Gent",
    "Gent (Carlierlaan)",
    "Gent (Lange Violettestraat)",
    "Genk",
    "Grimbergen",
    "Ham",
    "Hasselt",
    "Hoevenen",
    "Hoboken",
    "Houthalen-Helchteren",
    "Houtem",
    "Kallo",
    "Laakdal",
    "Mariakerke",
    "Mechelen",
    "Menen",
    "Merksem",
    "Mol",
    "Moerkerke",
    "Oostrozebeke",
    "Oosteeklo",
    "Oud-Turnhout",
    "Riemst",
    "Riemst",
    "Riemst",
    "Rieme",
    "Roeselare",
    "Schoten",
    "Sint-Kruiswinkel",
    "Sint-Pieters-Leeuw",
    "Sint-Pieters-Leeuw (3m)",
    "Sint-Stevens-Woluwe",
    "Steenokkerzeel",
    "Vilvoorde",
    "Walshoutem",
    "Wachtebeke",
    "Zelzate",
    "Zemst",
    "Zeebrugge",
    "Zeebrugge (Evendijk-Oost)",
    "Zottegem",
    "Zuidlede",
    "Zuidlede (Fence Line Z)",
    "Zwijndrecht",
    "Zwijndrecht (Binnenplein)",
    "Zwijndrecht (Neerstraat)",
    "Zwevegem"
)
    GROUP BY s.city, date, hour, m.parameter_id
    """

    df = pd.read_sql(query, conn)
    df.to_sql("fact_city_pollution", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✅ Created fact_city_pollution with {len(df)} rows.")

if __name__ == "__main__":
    create_dim_city()
    create_fact_city_pollution()