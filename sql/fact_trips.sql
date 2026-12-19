-- fact_trips: one row per validated trip, grain = one trip
CREATE TABLE fact_trips AS
SELECT
    row_id AS trip_id,
    CAST(tpep_pickup_datetime AS DATE) AS date_id,
    PULocationID AS pickup_zone_id,
    DOLocationID AS dropoff_zone_id,
    payment_type AS category_id,
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    DATE_DIFF('minute', tpep_pickup_datetime, tpep_dropoff_datetime) AS duration_minutes,
    trip_distance,
    fare_amount,
    total_amount,
    source_file
FROM loaded;