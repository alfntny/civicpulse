-- daily_summary: one row per pickup zone per day, grain = (zone_id, date_id)
CREATE TABLE daily_summary AS
SELECT
    pickup_zone_id AS zone_id,
    date_id,
    COUNT(*) AS trip_count,
    MEDIAN(duration_minutes) AS median_duration_minutes,
    QUANTILE_CONT(duration_minutes, 0.9) AS p90_duration_minutes,
    SUM(total_amount) AS total_revenue
FROM fact_trips
GROUP BY pickup_zone_id, date_id;