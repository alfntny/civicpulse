import pandas as pd
from pipeline.warehouse import build_warehouse

def test_warehouse_builds_and_reconciles(tmp_path):
    trips = pd.DataFrame({
        "tpep_pickup_datetime": [pd.Timestamp("2025-01-01 10:00:00"), pd.Timestamp("2025-01-01 10:00:30")],
        "tpep_dropoff_datetime": [pd.Timestamp("2025-01-01 10:05:00"), pd.Timestamp("2025-01-01 10:01:30")],
        "fare_amount": [10.0, 5.0],
        "total_amount": [12.0, 6.0],
        "passenger_count": [1, 2],
        "trip_distance": [2.5, 1.0],
        "payment_type": [1, 2],
        "PULocationID": [100, 101],
        "DOLocationID": [102, 103],
    })
    trips_file = tmp_path / "trips.parquet"
    trips.to_parquet(trips_file)

    zones = pd.DataFrame({
        "LocationID": [100, 101, 102, 103],
        "Zone": ["A", "B", "C", "D"],
        "Borough": ["Manhattan"] * 4,
        "service_zone": ["Yellow Zone"] * 4,
    })
    zone_file = tmp_path / "zones.csv"
    zones.to_csv(zone_file, index=False)

    con = build_warehouse(str(trips_file), str(zone_file))

    for table in ["dim_zone", "dim_category", "dim_date", "fact_trips", "daily_summary"]:
        count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert count > 0, f"{table} is empty"

    raw_n = con.execute("SELECT COUNT(*) FROM raw").fetchone()[0]
    fact_n = con.execute("SELECT COUNT(*) FROM fact_trips").fetchone()[0]
    rejects_n = con.execute("SELECT COUNT(*) FROM rejects").fetchone()[0]
    assert raw_n == fact_n + rejects_n

    # sub-minute precision: second trip is exactly 1.0 minutes (10:00:30 -> 10:01:30)
    duration = con.execute(
        "SELECT duration_minutes FROM fact_trips WHERE trip_distance = 1.0"
    ).fetchone()[0]
    assert abs(duration - 1.0) < 0.001