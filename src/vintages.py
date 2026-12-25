"""Point-in-time lookup and metrics for paired forecasts."""
from statistics import mean


def latest_known(records, cutoff):
    """One series and month. Caller enforces unique, timezone-aware timestamps."""
    eligible = [
        (timestamp, value)
        for timestamp, value in records
        if timestamp <= cutoff
    ]
    return max(eligible, key=lambda r: r[0])[1]


def mean_absolute_difference(left, right):
    """MAE for target/forecast or sensitivity for two aligned forecasts."""
    return mean(abs(a - b) for a, b in zip(left, right, strict=True))
