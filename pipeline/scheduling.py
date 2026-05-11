"""Map a post's slot (morning|midday|evening) to a concrete UTC ISO datetime."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def slot_to_iso_utc(
    slot: str,
    slots_config: dict,
    tz_name: str,
    base_date: datetime | None = None,
    offset_days: int = 1,
) -> str:
    """Return ISO-8601 UTC timestamp for `slot`, defaulting to tomorrow in `tz_name`.

    `slots_config` is e.g. {"morning": "08:00", "midday": "12:30", "evening": "20:00"}.
    """
    hhmm = slots_config.get(slot) or slots_config.get("midday") or "12:00"
    hour, minute = (int(x) for x in hhmm.split(":"))
    tz = ZoneInfo(tz_name)
    now_local = (base_date or datetime.now(tz)).astimezone(tz)
    target_local = (now_local + timedelta(days=offset_days)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )
    return target_local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
