-- dim_zone: one row per taxi zone (location_id), standing in for "service area / zone"
CREATE TABLE dim_zone AS
SELECT
    LocationID AS zone_id,
    Zone AS zone_name,
    Borough AS borough,
    service_zone
FROM read_csv_auto('data/raw/taxi_zone_lookup.csv');