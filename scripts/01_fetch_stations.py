import requests
import pandas as pd
import sqlite3
from pathlib import Path

DB_PATH = "air_quality.db"
API_URL = "https://geo.irceline.be/sos/api/v1/stations"
BRONZE_PATH = Path("data/bronze/stations.json")

# === City normalization mapping ===
CITY_NORMALIZATION = {
    # Brussel / Bruxelles
    "Bruxelles": "Brussel",
    "Brussel (Rue des Tanneurs)": "Brussel",
    "Brussel (Rue de Laeken)": "Brussel",
    "Brussel (Rue de Grand Ile)": "Brussel",
    "Brussel (Ganshoren)": "Brussel",
    "Brussel (Bld du Régent)": "Brussel",
    "Brussel (Bld du Midi)": "Brussel",
    "Brussel (Beliardstraat)": "Brussel",
    "Bruxelles (Parlement UE)": "Brussel",
    "Bruxelles (Sainte-Catherine)": "Brussel",

    # Antwerpen variants
    "Antwerpen (3M)": "Antwerpen",
    "Antwerpen (Ring)": "Antwerpen",
    "Antwerpen (Park Spoor Noord)": "Antwerpen",
    "Antwerpen (Van Averbekelaan)": "Antwerpen",
    "Antwerpen (Blancefloerlaan)": "Antwerpen",
    "Antwerpen (Burchtse Weel)": "Antwerpen",
    "Antwerpen (Belgiëelei)": "Antwerpen",
    "Antwerpen (Groenenborgerlaan)": "Antwerpen",
    "Fence Line ZO)": "Antwerpen",
    "Fence Line Z)": "Antwerpen",
    "Fence Line O)": "Antwerpen",
    "Fence Line W)": "Antwerpen",
    "Fence Line N)": "Antwerpen",

    # Other variants
    "BERENDRECHT": "Berendrecht",
    "Mechelen (Hendrik Speecqvest)": "Mechelen",
    "Gent (Lange Violettestraat)": "Gent",
    "Gent (Carlierlaan)": "Gent",
    "Sint-Pieters-Leeuw (3m)": "Sint-Pieters-Leeuw",
    "Zeebrugge (Evendijk-Oost)": "Zeebrugge",
    "Zwijndrecht (Neerstraat)": "Zwijndrecht",
    "Zwijndrecht (Binnenplein)": "Zwijndrecht",
}

def fetch_stations():
    print("📡 Fetching stations from IRCELINE API...")
    response = requests.get(API_URL)
    response.raise_for_status()
    data = response.json()

    BRONZE_PATH.parent.mkdir(parents=True, exist_ok=True)
    BRONZE_PATH.write_text(response.text)

    return data

def process_and_store(data):
    records = []
    for station in data:
        props = station.get("properties", {})
        coords = station.get("geometry", {}).get("coordinates", [None, None])
        label = props.get("label", "Unknown")

        # Extract city and neighborhood
        raw_location = label.split(" - ")[-1].strip()
        if "(" in raw_location and ")" in raw_location:
            city_part = raw_location.split(" (")[0].strip()
            neighborhood = raw_location.split(" (")[1].replace(")", "").strip()
        else:
            city_part = raw_location
            neighborhood = None

        # Normalize city
        city_normalized = CITY_NORMALIZATION.get(raw_location, city_part)

        records.append({
            "station_id": props.get("id"),
            "station_name": label,
            "city": city_normalized,
            "neighborhood": neighborhood,
            "latitude": coords[1],
            "longitude": coords[0],
            "active_parameters": None,
            "is_active": True
        })

    df = pd.DataFrame(records)

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("dim_station", conn, if_exists="replace", index=False)
    conn.close()

    print(f"✅ Loaded {len(df)} stations into dim_station with city & neighborhood.")

if __name__ == "__main__":
    data = fetch_stations()
    process_and_store(data)