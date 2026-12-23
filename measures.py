def calculate_volume(data):
    """Calculate the total unique volume of cases."""
    if data is None or data.empty:
        return 0

    if "REQ_NO" in data.columns:
        return int(data["REQ_NO"].nunique())

    return int(len(data))
    

def calculate_median_time_to_close(data):
    """Calculate the median time taken to close cases."""
    pass


def calculate_90th_percentile_time_to_close(data):
    """Calculate the 90th percentile time taken to close cases."""
    pass


def calculate_open_backlog(data):
    """Calculate the number of cases currently open."""
    pass


def calculate_share_closed_within_allowed_time(data):
    """Calculate the percentage of cases closed within the allowed time."""
    pass
