-- sql/station_coverage_by_city.sql
SELECT city, COUNT(*) as station_count
FROM dim_station
GROUP BY city
ORDER BY station_count DESC;