"""Shared time helpers for weather collection windows."""
from datetime import datetime, time, timedelta


def is_collection_hour(hour: int, start_hour: int, end_hour: int, interval_hours: int) -> bool:
    """Return True when an hour is inside the window and aligned to the interval."""
    return (
        start_hour <= hour <= end_hour
        and (hour - start_hour) % interval_hours == 0
    )


def format_collection_timestamp(timestamp: datetime) -> str:
    """Format timestamps consistently for API and ground-truth comparison."""
    return timestamp.strftime('%Y-%m-%d %H:00')


def nearest_collection_timestamp(
    timestamp: datetime,
    target_date,
    start_hour: int,
    end_hour: int,
    interval_hours: int,
) -> str:
    """
    Align a timestamp to the nearest configured collection slot.

    This is mainly for APIs whose free forecast slots are fixed in UTC and may
    land on half-hour local times, such as OpenWeatherMap's 3-hour forecast.
    """
    candidates = []
    for hour in range(start_hour, end_hour + 1, interval_hours):
        candidates.append(datetime.combine(target_date, time(hour), tzinfo=timestamp.tzinfo))

    nearest = min(candidates, key=lambda candidate: abs(candidate - timestamp))
    max_delta = timedelta(minutes=(interval_hours * 60) / 2)
    if abs(nearest - timestamp) <= max_delta:
        return format_collection_timestamp(nearest)

    return None
