-- Dimension: Station
CREATE TABLE IF NOT EXISTS dim_station (
    station_id TEXT PRIMARY KEY,
    station_name TEXT,
    city TEXT,
    latitude REAL,
    longitude REAL,
    active_parameters TEXT,
    is_active BOOLEAN
);

-- Dimension: Parameter
CREATE TABLE IF NOT EXISTS dim_parameter (
    parameter_id TEXT PRIMARY KEY,
    name TEXT,
    unit TEXT
);

-- Dimension: Date
CREATE TABLE IF NOT EXISTS dim_date (
    date_id DATE PRIMARY KEY,
    year INTEGER,
    month INTEGER,
    day INTEGER,
    weekday INTEGER,
    day_name TEXT,
    is_weekend BOOLEAN,
    week_of_year INTEGER
);

-- Fact: Pollution measurement (Silver)
CREATE TABLE IF NOT EXISTS fact_pollution_measurement (
    timestamp TEXT,
    station_id TEXT,
    parameter_id TEXT,
    value REAL,
    quality_flag TEXT,
    FOREIGN KEY(station_id) REFERENCES dim_station(station_id),
    FOREIGN KEY(parameter_id) REFERENCES dim_parameter(parameter_id)
);

-- Fact: Aggregated pollution per city (Gold)
CREATE TABLE IF NOT EXISTS fact_city_pollution (
    city TEXT,
    date_id DATE,
    hour INTEGER,
    parameter_id TEXT,
    avg_value REAL,
    num_stations INTEGER,
    FOREIGN KEY(parameter_id) REFERENCES dim_parameter(parameter_id),
    FOREIGN KEY(date_id) REFERENCES dim_date(date_id)
);