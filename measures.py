def calculate_volume(data):
    """Calculate the total unique volume of cases."""
    if data is None or data.empty:
        return 0

    if "REQ_NO" in data.columns:
        return int(data["REQ_NO"].nunique())

    return int(len(data))
    

def calculate_median_time_to_close(data):
    """Calculate the median time taken to close cases in hours."""
    import pandas as pd

    if data is None or data.empty:
        return 0

    required = ["RAISED_ON", "COMPLETED_ON"]
    if not all(col in data.columns for col in required):
        return 0

    raised = data["RAISED_ON"].apply(
        lambda x: pd.to_datetime(x, errors="coerce", dayfirst=True)
    )
    completed = data["COMPLETED_ON"].apply(
        lambda x: pd.to_datetime(x, errors="coerce", dayfirst=True)
    )

    duration = (completed - raised).dt.total_seconds() / 3600
    duration = duration.dropna()
    duration = duration[duration >= 0]

    if duration.empty:
        return 0

    return round(float(duration.median()), 2)

def calculate_90th_percentile_time_to_close(data):
    """Calculate the 90th percentile time to close cases in hours."""
    import pandas as pd

    if data is None or data.empty:
        return 0

    required = ["RAISED_ON", "COMPLETED_ON"]
    if not all(col in data.columns for col in required):
        return 0

    raised = pd.to_datetime(data["RAISED_ON"], errors="coerce", dayfirst=True)
    completed = pd.to_datetime(data["COMPLETED_ON"], errors="coerce", dayfirst=True)

    duration = (completed - raised).dt.total_seconds() / 3600
    duration = duration.dropna()
    duration = duration[duration >= 0]

    if duration.empty:
        return 0

    return round(float(duration.quantile(0.90)), 2)


def calculate_open_backlog(data):
    """Calculate the number of requests not yet completed."""
    if data is None or data.empty:
        return 0

    if "STATUS" not in data.columns:
        return 0

    status = data["STATUS"].fillna("").astype(str).str.strip().str.upper()

    pending = data[status != "COMPLETED"]

    if "REQ_NO" in pending.columns:
        return int(pending["REQ_NO"].nunique())

    return int(len(pending))

def calculate_share_closed_within_allowed_time(data, targets=None):
    """Calculate percentage of completed cases closed within SLA."""

    import pandas as pd
    from datetime import time

    if data is None or data.empty:
        return 0

    if targets is None:
        targets = pd.read_csv("AEFS_requests_targets.csv")

    required = [
        "SITE", "PRIORITY", "RAISED_ON",
        "COMPLETED_ON", "STATUS"
    ]

    if not all(col in data.columns for col in required):
        return 0

    requests = data.copy()
    targets = targets.copy()

    requests["STATUS"] = (
        requests["STATUS"].astype(str).str.strip().str.upper()
    )

    requests = requests[requests["STATUS"] == "COMPLETED"].copy()

    if requests.empty:
        return 0

    requests["PRIORITY"] = (
        requests["PRIORITY"].astype(str).str.strip().str.upper()
    )

    priority_map = {
        "URGENT": "P1",
        "P1": "P1",
        "HIGH": "P2",
        "P2": "P2",
        "P3": "P3"
    }

    requests["SLA_PRIORITY"] = requests["PRIORITY"].map(priority_map)

    requests["RAISED_ON"] = pd.to_datetime(
        requests["RAISED_ON"], errors="coerce", dayfirst=True
    )

    requests["COMPLETED_ON"] = pd.to_datetime(
        requests["COMPLETED_ON"], errors="coerce", dayfirst=True
    )

    requests = requests.dropna(
        subset=["RAISED_ON", "COMPLETED_ON", "SLA_PRIORITY"]
    )

    requests["SITE_KEY"] = (
        requests["SITE"].astype(str).str.strip().str.upper()
    )

    targets["SITE_KEY"] = (
        targets["SITE"].astype(str).str.strip().str.upper()
    )

    requests = requests.merge(
        targets[["SITE_KEY", "P1_HRS", "P2_HRS",
                 "P3_HRS", "HOURS_BASIS"]],
        on="SITE_KEY",
        how="left"
    )

    requests["ALLOWED_HOURS"] = requests.apply(
        lambda row: row[row["SLA_PRIORITY"] + "_HRS"],
        axis=1
    )

    requests = requests.dropna(subset=["ALLOWED_HOURS"])

    def working_hours(start, end):
        total = 0.0

        while start.date() <= end.date():
            if start.weekday() != 6:
                day_start = pd.Timestamp.combine(
                    start.date(), time(9, 0)
                )
                day_end = pd.Timestamp.combine(
                    start.date(), time(18, 0)
                )

                interval_start = max(start, day_start)
                interval_end = min(end, day_end)

                if interval_end > interval_start:
                    total += (
                        interval_end - interval_start
                    ).total_seconds() / 3600

            start = (
                pd.Timestamp(start.date()) + pd.Timedelta(days=1)
            )

        return total

    def within_sla(row):
        if row["COMPLETED_ON"] < row["RAISED_ON"]:
            return False

        if str(row["HOURS_BASIS"]).strip().upper() == "WORKING":
            actual = working_hours(
                row["RAISED_ON"], row["COMPLETED_ON"]
            )
        else:
            actual = (
                row["COMPLETED_ON"] - row["RAISED_ON"]
            ).total_seconds() / 3600

        return actual <= float(row["ALLOWED_HOURS"])

    if requests.empty:
        return 0

    successful = requests.apply(within_sla, axis=1).sum()

    return round(
        (successful / len(requests)) * 100, 2
    )
