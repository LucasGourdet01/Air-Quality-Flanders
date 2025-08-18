# Air Quality Analysis in Flanders using IRCELINE Open Data

## Objective

This project processes open air quality data from IRCELINE to support the Flemish government's efforts in tracking and improving environmental conditions. It builds a complete data pipeline that enables:

- Identification of the most polluted cities in Flanders
- Hourly pollution tracking per city
- Evaluation of station coverage and data representativeness

The final dataset is suitable for use in analytical tools like Power BI or SQL-based dashboards.

---

## Data Source

All data is sourced from the IRCELINE Sensor Observation Service API:
- Stations metadata: `https://geo.irceline.be/sos/api/v1/stations`
- Timeseries metadata and values: `https://geo.irceline.be/sos/api/v1/timeseries`

Targeted pollutants:
- PM10
- PM2.5
- NO2
- CO2
- SO2

---

## Pipeline Structure

The pipeline follows a medallion architecture:

### Bronze Layer
- Raw station and timeseries metadata saved locally in `data/bronze/`

### Silver Layer
- Enriched and cleaned data written into a local SQLite database (`air_quality.db`)
- Dimensional tables:
  - `dim_station`: station metadata with city and neighborhood extraction
  - `dim_city`: list of distinct cities
  - `dim_date`: date dimension (optional)

### Gold Layer
- `fact_city_pollution`: hourly pollutant averages per city, parameter, and hour
- Aggregates pollution across available stations per city
Note: Only cities located in Flanders are included in the final `fact_city_pollution` output. A curated whitelist of Flemish municipalities is used to filter results during aggregation. This ensures that non-Flemish cities (e.g., Liège, Charleroi) are excluded from the final reports and rankings.

---

## Folder Structure

AIR-QUALITY-FLANDERS/
├── data/
│   └── bronze/               # Raw API exports (stations.json, timeseries.json)
├── exports/                  # Power BI-ready CSVs
├── scripts/                  # Pipeline logic and analysis scripts
├── sql/                      # SQL queries for reporting
├── air_quality.db            # Local SQLite database (generated)
├── requirements.txt          # Python dependencies
└── README.md                 # This file

---

## Execution Order

You can run the pipeline step-by-step as follows:


```bash
# 0. Install necessary requirements
pip install -r  requirements.txt

# 1. Fetch and store station metadata
python scripts/01_fetch_stations.py

# 2. Fetch timeseries data for selected pollutants and stations
python scripts/02_fetch_timeseries.py

# 3. Aggregate data into city-level fact table
python scripts/03_aggregate_city_pollution.py

# 4. Run business-focused queries (Top 10, hourly view, station coverage)
python scripts/04_run_analysis.py

# 5. (Optional) Generate date dimension
python scripts/05_generate_dim_date.py

# 6. (Optional) Export final tables to CSV for Power BI
python scripts/06_export_powerbi_data.py

Business Questions Answered

1. What are the 10 most polluted cities?

Provided by:
	•	sql/top_10_polluted_cities.sql
	•	Aggregated over 30 days per pollutant

2. What does hourly pollution look like in a given city?

Provided by:
	•	sql/hourly_pollution_by_city.sql

3. How many stations are available per city?

Provided by:
	•	sql/station_coverage_by_city.sql

⸻

Known Limitations
	•	Coverage for CO2 and SO2 is lower due to limited availability in IRCELINE’s published timeseries.
	•	City names are parsed from the station labels; small inconsistencies are normalized via a mapping table.
	•	Data is modeled to support further extension with additional parameters and spatial analysis if needed.
    -   While the pipeline includes all pollutant data from IRCELINE, only Flemish cities are retained for reporting to meet the assignment’s geographic requirements.

⸻

Requirements
	•	Python 3.9+
	•	See requirements.txt for dependencies:
	•	pandas
	•	requests
	•	geopandas
	•	shapely
	•	sqlite3
	•	tqdm