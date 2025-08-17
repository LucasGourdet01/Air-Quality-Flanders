WITH pollutant_avg_per_city AS (
    SELECT city, parameter_id, AVG(avg_value) AS avg_pollutant
    FROM fact_city_pollution
    GROUP BY city, parameter_id
)

SELECT city, ROUND(AVG(avg_pollutant), 1) AS pollution_index
FROM pollutant_avg_per_city
GROUP BY city
ORDER BY pollution_index DESC
LIMIT 10;