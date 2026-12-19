import sys
from pathlib import Path
from pipeline.validate import validate

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
SQL_FILES = ["dim_zone.sql", "dim_category.sql", "dim_date.sql", "fact_trips.sql", "daily_summary.sql"]

def build_warehouse(source_file: str):
    con = validate(source_file)
    for fname in SQL_FILES:
        sql = (SQL_DIR / fname).read_text()
        con.execute(sql)
    print("warehouse tables created:", ", ".join(f.replace(".sql", "") for f in SQL_FILES))
    return con

if __name__ == "__main__":
    build_warehouse(sys.argv[1] if len(sys.argv) > 1 else "data/raw/yellow_tripdata_2025-01.parquet")