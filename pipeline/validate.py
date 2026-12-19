import duckdb
import sys
from pathlib import Path

def validate(source_file: str):
    con = duckdb.connect()
    name = Path(source_file).name
    con.execute(f"""
        CREATE TABLE raw AS
        SELECT *, '{name}' AS source_file, ROW_NUMBER() OVER () AS row_id
        FROM read_parquet('{source_file}')
    """)

    con.execute("""
        CREATE TABLE rejects AS
        SELECT *, 'EMPTY_DATE' AS reason_code FROM raw
        WHERE tpep_pickup_datetime IS NULL OR tpep_dropoff_datetime IS NULL
    """)
    con.execute("""
        INSERT INTO rejects
        SELECT *, 'PICKUP_AFTER_DROPOFF' FROM raw
        WHERE tpep_pickup_datetime > tpep_dropoff_datetime
        AND row_id NOT IN (SELECT row_id FROM rejects)
    """)
    con.execute("""
        INSERT INTO rejects
        SELECT *, 'NEGATIVE_AMOUNT' FROM raw
        WHERE (fare_amount < 0 OR total_amount < 0)
        AND row_id NOT IN (SELECT row_id FROM rejects)
    """)
    con.execute("""
        INSERT INTO rejects
        SELECT *, 'INVALID_PASSENGER_COUNT' FROM raw
        WHERE (passenger_count IS NULL OR passenger_count <= 0)
        AND row_id NOT IN (SELECT row_id FROM rejects)
    """)
    con.execute("""
        INSERT INTO rejects
        SELECT *, 'ZERO_OR_NEGATIVE_DISTANCE' FROM raw
        WHERE trip_distance <= 0
        AND row_id NOT IN (SELECT row_id FROM rejects)
    """)

    con.execute("""
        CREATE TABLE loaded AS
        SELECT * FROM raw
        WHERE row_id NOT IN (SELECT row_id FROM rejects)
    """)

    raw_n = con.execute("SELECT COUNT(*) FROM raw").fetchone()[0]
    loaded_n = con.execute("SELECT COUNT(*) FROM loaded").fetchone()[0]
    reject_n = con.execute("SELECT COUNT(*) FROM rejects").fetchone()[0]
    assert raw_n == loaded_n + reject_n, f"mismatch: raw={raw_n} loaded={loaded_n} rejects={reject_n}"
    print(f"raw={raw_n} loaded={loaded_n} rejects={reject_n}")
    return con

if __name__ == "__main__":
    validate(sys.argv[1] if len(sys.argv) > 1 else "data/raw/yellow_tripdata_2025-01.parquet")