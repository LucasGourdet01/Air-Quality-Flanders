-- sql/hourly_pollution_by_city.sql
-- Replace 'Antwerpen' with your desired city
SELECT date, hour, parameter_id, ROUND(avg_value, 1) as value
FROM fact_city_pollution
WHERE city = 'Antwerpen'
ORDER BY date DESC, hour DESC;