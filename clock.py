from datetime import datetime, timedelta, timezone


def utc_now():
    # Always use timezone-aware UTC.
    return datetime.now(timezone.utc)