-- dim_date: one row per calendar date present in the loaded data
CREATE TABLE dim_date AS
SELECT DISTINCT
    CAST(tpep_pickup_datetime AS DATE) AS date_id,
    EXTRACT(year FROM tpep_pickup_datetime) AS year,
    EXTRACT(month FROM tpep_pickup_datetime) AS month,
    EXTRACT(day FROM tpep_pickup_datetime) AS day,
    EXTRACT(dow FROM tpep_pickup_datetime) AS day_of_week
FROM loaded;