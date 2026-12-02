from datetime import datetime, timedelta, timezone


def utc_now():
    return datetime.now(timezone.utc)