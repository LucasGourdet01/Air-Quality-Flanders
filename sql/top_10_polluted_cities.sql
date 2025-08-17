-- sql/top_10_polluted_cities.sql
SELECT city, parameter_id, ROUND(AVG(avg_value), 1) AS avg_pollution
FROM fact_city_pollution
GROUP BY city, parameter_id
ORDER BY avg_pollution DESC
LIMIT 10;