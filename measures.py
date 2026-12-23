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

def calculate_share_closed_within_allowed_time(data):
    """Calculate the percentage of cases closed within the allowed time."""
    pass
