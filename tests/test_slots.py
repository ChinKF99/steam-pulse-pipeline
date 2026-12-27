from datetime import datetime, timezone

import pytest

from src.slots import current_slot


def test_time_is_floored_to_the_15_minute_slot():
    now = datetime(2026, 1, 1, 10, 17, 42, 500000, tzinfo=timezone.utc)
    assert current_slot(now) == datetime(2026, 1, 1, 10, 15, 0, tzinfo=timezone.utc)