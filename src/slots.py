from datetime import datetime, timezone

SLOT_MINUTES = 15


def current_slot(now: datetime | None = None, minutes: int = SLOT_MINUTES) -> datetime:
    if 60 % minutes != 0:
        raise ValueError("minutes must divide 60 evenly")
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    now = now.astimezone(timezone.utc)
    floored_minute = (now.minute // minutes) * minutes
    return now.replace(minute=floored_minute, second=0, microsecond=0)