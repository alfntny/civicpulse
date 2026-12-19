import pandas as pd
from pipeline.validate import validate

def test_empty_date_goes_to_rejects(tmp_path):
    df = pd.DataFrame({
        "tpep_pickup_datetime": [pd.Timestamp("2025-01-01"), None],
        "tpep_dropoff_datetime": [pd.Timestamp("2025-01-01 01:00"), pd.Timestamp("2025-01-01 02:00")],
        "fare_amount": [10.0, 15.0],
        "total_amount": [12.0, 18.0],
        "passenger_count": [1, 1],
        "trip_distance": [2.5, 3.0],
    })
    test_file = tmp_path / "test.parquet"
    df.to_parquet(test_file)

    con = validate(str(test_file))
    rejects = con.execute("SELECT * FROM rejects WHERE reason_code = 'EMPTY_DATE'").fetchdf()
    assert len(rejects) == 1
    assert rejects.iloc[0]["source_file"] == "test.parquet"