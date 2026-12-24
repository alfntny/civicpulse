import sys
from pathlib import Path
from pipeline.validate import validate

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
SQL_FILES = ["dim_zone.sql", "dim_category.sql", "dim_date.sql", "fact_trips.sql", "daily_summary.sql"]
DEFAULT_ZONE_LOOKUP = "data/raw/taxi_zone_lookup.csv"

def build_warehouse(source_file: str, zone_lookup_path: str = DEFAULT_ZONE_LOOKUP):
    zone_lookup = Path(zone_lookup_path)
    if not zone_lookup.exists():
        raise FileNotFoundError(f"Zone lookup file not found: {zone_lookup_path}")

    con = validate(source_file)
    for fname in SQL_FILES:
        sql = (SQL_DIR / fname).read_text()
        sql = sql.replace("{zone_lookup_path}", str(zone_lookup).replace("\\", "/"))
        con.execute(sql)
    print("warehouse tables created:", ", ".join(f.replace(".sql", "") for f in SQL_FILES))
    return con

if __name__ == "__main__":
    build_warehouse(
        sys.argv[1] if len(sys.argv) > 1 else "data/raw/yellow_tripdata_2025-01.parquet",
        sys.argv[2] if len(sys.argv) > 2 else DEFAULT_ZONE_LOOKUP,
    )