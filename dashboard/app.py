import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tempfile
import urllib.request
from pathlib import Path

import streamlit as st
import pandas as pd

from pipeline.warehouse import build_warehouse

TRIP_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
ZONE_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi+_zone_lookup.csv"

st.set_page_config(page_title="CivicPulse Dashboard", layout="wide")
st.title("CivicPulse Operations Dashboard")


@st.cache_resource
def get_connection():
    local_trip = Path("data/raw/yellow_tripdata_2025-01.parquet")
    local_zone = Path("data/raw/taxi_zone_lookup.csv")

    if local_trip.exists() and local_zone.exists():
        return build_warehouse(str(local_trip), str(local_zone))

    tmp = Path(tempfile.gettempdir())
    trip_file = tmp / "yellow_tripdata_2025-01.parquet"
    zone_file = tmp / "taxi_zone_lookup.csv"

    for target, url in [(trip_file, TRIP_URL), (zone_file, ZONE_URL)]:
        if target.exists():
            continue
        last_err = None
        for attempt in range(5):
            try:
                urllib.request.urlretrieve(url, target)
                break
            except Exception as e:
                last_err = e
        else:
            raise RuntimeError(f"Failed to download {url} after 5 attempts: {last_err}")

    return build_warehouse(str(trip_file), str(zone_file))


con = get_connection()

# ---- Filters ----
min_date, max_date = con.execute("SELECT MIN(date_id), MAX(date_id) FROM dim_date").fetchone()
categories = [r[0] for r in con.execute("SELECT category_name FROM dim_category ORDER BY category_name").fetchall()]
boroughs = [r[0] for r in con.execute("SELECT DISTINCT borough FROM dim_zone ORDER BY borough").fetchall()]

st.sidebar.header("Filters")
date_range = st.sidebar.date_input("Date range", (min_date, max_date), min_value=min_date, max_value=max_date)
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)
selected_areas = st.sidebar.multiselect("Area (borough)", boroughs, default=boroughs)

start_date, end_date = (date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (min_date, max_date))

cat_list = "', '".join(selected_categories) if selected_categories else "__none__"
area_list = "', '".join(selected_areas) if selected_areas else "__none__"

# ---- Ranked table: by area ----
ranked = con.execute(f"""
    SELECT
        z.borough AS area,
        COUNT(*) AS trip_count,
        ROUND(MEDIAN(f.duration_minutes), 2) AS median_duration_min,
        ROUND(QUANTILE_CONT(f.duration_minutes, 0.9), 2) AS p90_duration_min,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_trips f
    JOIN dim_zone z ON f.pickup_zone_id = z.zone_id
    JOIN dim_category c ON f.category_id = c.category_id
    WHERE f.date_id BETWEEN '{start_date}' AND '{end_date}'
      AND c.category_name IN ('{cat_list}')
      AND z.borough IN ('{area_list}')
    GROUP BY z.borough
    ORDER BY trip_count DESC
""").fetchdf()

st.subheader("Ranked table — by area")
st.dataframe(ranked, use_container_width=True)

# ---- Trend chart: by day ----
trend = con.execute(f"""
    SELECT
        f.date_id AS date,
        COUNT(*) AS trip_count
    FROM fact_trips f
    JOIN dim_zone z ON f.pickup_zone_id = z.zone_id
    JOIN dim_category c ON f.category_id = c.category_id
    WHERE f.date_id BETWEEN '{start_date}' AND '{end_date}'
      AND c.category_name IN ('{cat_list}')
      AND z.borough IN ('{area_list}')
    GROUP BY f.date_id
    ORDER BY f.date_id
""").fetchdf()

st.subheader("Trend — volume by day")
st.line_chart(trend.set_index("date"))