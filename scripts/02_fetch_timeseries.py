import requests
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from tqdm import tqdm
import time

# === CONFIG ===
TIMESERIES_URL = "https://geo.irceline.be/sos/api/v1/timeseries"
GETDATA_TEMPLATE = "https://geo.irceline.be/sos/api/v1/timeseries/{id}/getData?timespan={start}/{end}"

BRONZE_PATH = Path("data/bronze/timeseries.json")
DB_PATH = "air_quality.db"
RELEVANT_PHENOMENA = {"PM10", "PM2.5", "NO2", "CO2", "SO2"}


def fetch_timeseries_list():
    print("📥 Fetching full timeseries list...")
    resp = requests.get(TIMESERIES_URL)
    resp.raise_for_status()
    data = resp.json()
    BRONZE_PATH.parent.mkdir(parents=True, exist_ok=True)
    BRONZE_PATH.write_text(json.dumps(data, indent=2))
    return data

def get_station_ids():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT station_id FROM dim_station")
    rows = cursor.fetchall()
    conn.close()
    return set(str(r[0]) for r in rows)

def fetch_measurements(ts_id, start, end):
    url = GETDATA_TEMPLATE.format(id=ts_id, start=start, end=end)
    for attempt in range(3):
        try:
            resp = requests.get(url)
            resp.raise_for_status()
            return resp.json().get("values", [])
        except Exception as e:
            print(f"⚠️  Error fetching {ts_id} attempt {attempt + 1}: {e}")
            time.sleep(2)
    return []

def store_measurements(conn, station_id, parameter_id, values):
    if not values or not isinstance(values, list):
        print(f"🔸 No data for {parameter_id} at station {station_id}")
        return

    records = []

    for row in values:
        if isinstance(row, dict):
            # New format: {'timestamp': 1754668800000, 'value': 18.5}
            ts_raw = row.get("timestamp")
            value = row.get("value")

            if ts_raw is None or value is None:
                continue

            try:
                # Convert UNIX timestamp in milliseconds to ISO string
                dt = datetime.utcfromtimestamp(ts_raw / 1000.0)
                records.append((dt.isoformat(), station_id, parameter_id, value, None))
            except Exception as e:
                print(f"❌ Error parsing timestamp {ts_raw}: {e}")
                continue

        elif isinstance(row, list) and len(row) == 2:
            # Old format fallback (if ever used again)
            ts, value = row
            if ts in ("", None) or value in ("", None):
                continue
            try:
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                records.append((dt.isoformat(), station_id, parameter_id, value, None))
            except Exception as e:
                print(f"❌ Error parsing timestamp {ts}: {e}")
                continue

    print(f"🟢 Prepared {len(records)} records for insert: {parameter_id} at {station_id}")

    if records:
        try:
            cursor = conn.cursor()
            cursor.executemany("""
                INSERT INTO fact_pollution_measurement (timestamp, station_id, parameter_id, value, quality_flag)
                VALUES (?, ?, ?, ?, ?)
            """, records)
            conn.commit()
            print(f"✅ Inserted {len(records)} records.")
        except Exception as e:
            print(f"❌ DB insert failed for {station_id}-{parameter_id}: {e}")
    else:
        print(f"🔸 No valid records to insert for {station_id} - {parameter_id}")


def filter_relevant_timeseries(timeseries_list, station_ids):
    relevant_ts = []

    POLLUTANT_SYNONYMS = {
        "PARTICULATE MATTER < 10": "PM10",
        "PARTICULATE MATTER < 2.5": "PM2.5",
        "PM10": "PM10",
        "PM2.5": "PM2.5",
        "PM2,5": "PM2.5",
        "PM25": "PM2.5",
        "NITROGEN DIOXIDE": "NO2",
        "NO2": "NO2",
        "CARBON DIOXIDE": "CO2",
        "CO2": "CO2",
        "SULPHUR DIOXIDE": "SO2",     # ✅ UK spelling!
        "SULFUR DIOXIDE": "SO2",      # US spelling (if it appears)
        "SO2": "SO2",
    }

    for ts in timeseries_list:
        label = ts.get("label", "")
        normalized_label = label.upper().replace(",", ".").replace("₂", "2")
        station_obj = ts.get("station", {})
        station_id = str(station_obj.get("properties", {}).get("id"))

        if station_id not in station_ids:
            continue

        for raw, canonical in POLLUTANT_SYNONYMS.items():
            if raw in normalized_label:
                ts["station_id"] = station_id
                ts["pollutant"] = canonical
                relevant_ts.append(ts)
                break

    # Count matches
    from collections import Counter
    phenomena_found = Counter(ts["pollutant"] for ts in relevant_ts if "pollutant" in ts)
    print(f"🔍 Pollutant match summary: {dict(phenomena_found)}")

    return relevant_ts

def main():
    if not BRONZE_PATH.exists():
        data = fetch_timeseries_list()
    else:
        data = json.loads(BRONZE_PATH.read_text())

    print("🔎 Filtering relevant timeseries...")
    station_ids = get_station_ids()
    relevant_ts = filter_relevant_timeseries(data, station_ids)
    print(f"✅ Found {len(relevant_ts)} relevant pollutant/station combinations.")

    if not relevant_ts:
        print("⚠️  No relevant timeseries found. Exiting.")
        return

    conn = sqlite3.connect(DB_PATH)

    # Use last 30 days for now
    end = datetime.utcnow()
    start = end - timedelta(days=30)
    start_str = start.isoformat(timespec="seconds") + "Z"
    end_str = end.isoformat(timespec="seconds") + "Z"

    print(f"📊 Fetching hourly data from {start_str} to {end_str}...")
    for ts in tqdm(relevant_ts):
        station_id = ts["station_id"]
        parameter_id = ts["pollutant"]
        ts_id = ts["id"]

        values = fetch_measurements(ts_id, start_str, end_str)
        print(f"ℹ️  {parameter_id} at station {station_id} → {len(values)} rows")

        print(f"📤 Sample values for {parameter_id} at station {station_id}:")
        for i, row in enumerate(values[:5]):
            print(f"  {row}")

        store_measurements(conn, station_id, parameter_id, values)

    conn.close()
    print("✅ Done. All measurements stored in fact_pollution_measurement.")

if __name__ == "__main__":
    main()