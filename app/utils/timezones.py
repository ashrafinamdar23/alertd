# requirements.txt
# tzdata  # <- add this if your OS image might not have tzdata (Windows/alpine)

# app/utils/timezones.py
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo, available_timezones

def _format_offset(td: timedelta) -> str:
    # td is the offset from UTC, e.g. timedelta(seconds=19800) for +05:30
    total_minutes = int(td.total_seconds() // 60)
    sign = "+" if total_minutes >= 0 else "-"
    total_minutes = abs(total_minutes)
    hh, mm = divmod(total_minutes, 60)
    return f"UTC{sign}{hh:02d}:{mm:02d}"

def all_timezones_with_labels(now_utc: datetime | None = None) -> list[dict]:
    """Return [{"value": tz, "label": "(UTC±HH:MM) Region/City"}, ...] sorted by (offset, name)."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    items = []
    for tzname in sorted(available_timezones()):  # IANA set
        tz = ZoneInfo(tzname)
        offset = now_utc.astimezone(tz).utcoffset() or timedelta(0)
        label = f"({_format_offset(offset)}) {tzname}"
        items.append({
            "value": tzname,
            "label": label,
            "offset_minutes": int(offset.total_seconds() // 60),
        })
    # Sort primarily by current offset, secondarily by name
    items.sort(key=lambda x: (x["offset_minutes"], x["value"]))
    # Drop offset_minutes from payload if you don’t need it on the client
    for it in items:
        it.pop("offset_minutes", None)
    return items
