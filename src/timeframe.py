"""Timeframe parsing and Google Health API v4 AIP-160 filter builder."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Literal

RecordType = Literal["interval", "sample", "daily", "sleep", "exercise", "session"]

_RELATIVE_RE = re.compile(r"^\s*(\d+)\s*([mhdw])\s*$", re.IGNORECASE)
_RANGE_RE = re.compile(r"^\s*(.+?)\s+(?:to|\.\.)\s+(.+?)\s*$", re.IGNORECASE)


def _parse_iso_datetime(value: str) -> datetime:
    """Parse an ISO-8601 date or datetime string into a UTC-aware datetime."""
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def parse_timeframe(
    timeframe: str,
    now: datetime | None = None,
) -> tuple[datetime, datetime]:
    """Parse a relative timeframe (e.g. '1h', '1d', '7d') or date range.

    Returns:
        (start_utc, end_utc) as timezone-aware UTC datetimes.
    """
    ref = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)

    rel_match = _RELATIVE_RE.match(timeframe)
    if rel_match:
        amount = int(rel_match.group(1))
        unit = rel_match.group(2).lower()
        if amount <= 0:
            raise ValueError(f"Relative timeframe must be positive, got: {timeframe!r}")
        delta_map = {
            "m": timedelta(minutes=amount),
            "h": timedelta(hours=amount),
            "d": timedelta(days=amount),
            "w": timedelta(weeks=amount),
        }
        return ref - delta_map[unit], ref

    range_match = _RANGE_RE.match(timeframe)
    if range_match:
        start_dt = _parse_iso_datetime(range_match.group(1))
        end_dt = _parse_iso_datetime(range_match.group(2))
        if end_dt <= start_dt:
            raise ValueError(f"Range end must be strictly after start, got: {timeframe!r}")
        return start_dt, end_dt

    raise ValueError(
        f"Invalid timeframe {timeframe!r}. Expected relative (e.g. '1h', '1d', '7d') "
        "or range (e.g. '2026-03-01 to 2026-03-08')."
    )


def _to_rfc3339(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _to_civil_datetime(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def _to_date(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")


def build_filter(
    data_type: str,
    record_type: RecordType,
    timeframe: str,
    now: datetime | None = None,
) -> str:
    """Build an AIP-160 filter string for Google Health API v4 dataPoints queries."""
    start_dt, end_dt = parse_timeframe(timeframe, now=now)
    snake_type = data_type.replace("-", "_")

    if record_type == "interval":
        field = f"{snake_type}.interval.start_time"
        return f'{field} >= "{_to_rfc3339(start_dt)}" AND {field} < "{_to_rfc3339(end_dt)}"'

    if record_type == "sample":
        field = f"{snake_type}.sample_time.physical_time"
        return f'{field} >= "{_to_rfc3339(start_dt)}" AND {field} < "{_to_rfc3339(end_dt)}"'

    if record_type == "daily":
        field = f"{snake_type}.date"
        return f'{field} >= "{_to_date(start_dt)}" AND {field} < "{_to_date(end_dt)}"'

    if record_type == "sleep":
        field = "sleep.interval.end_time"
        return f'{field} >= "{_to_rfc3339(start_dt)}" AND {field} < "{_to_rfc3339(end_dt)}"'

    if record_type == "exercise":
        field = "exercise.interval.civil_start_time"
        return (
            f'{field} >= "{_to_civil_datetime(start_dt)}" '
            f'AND {field} < "{_to_civil_datetime(end_dt)}"'
        )

    if record_type == "session":
        field = f"{snake_type}.interval.start_time"
        return f'{field} >= "{_to_rfc3339(start_dt)}" AND {field} < "{_to_rfc3339(end_dt)}"'

    raise ValueError(f"Unsupported record_type: {record_type!r}")
