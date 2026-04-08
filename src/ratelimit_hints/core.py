from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Mapping


@dataclass(frozen=True)
class WaitHint:
    source: str
    wait_seconds: float
    reset_at: datetime | None = None
    raw_value: str | None = None


def parse_retry_after(value: str | None, *, now: datetime | None = None) -> float | None:
    if value is None:
        return None

    text = value.strip()
    if not text:
        return None

    try:
        return max(0.0, float(text))
    except ValueError:
        pass

    current = _normalize_now(now)
    try:
        parsed = parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError, OverflowError):
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)

    return max(0.0, (parsed.astimezone(UTC) - current).total_seconds())


def parse_rate_limit_reset(
    value: str | None,
    *,
    now: datetime | None = None,
    unix_threshold: int = 1_000_000_000,
) -> float | None:
    if value is None:
        return None

    text = value.strip()
    if not text:
        return None

    try:
        raw_number = float(text)
    except ValueError:
        return None

    current = _normalize_now(now)
    current_ts = current.timestamp()

    if raw_number >= unix_threshold and raw_number > current_ts:
        return max(0.0, raw_number - current_ts)

    return max(0.0, raw_number)


def get_wait_hint(
    headers: Mapping[str, str] | None,
    *,
    now: datetime | None = None,
    minimum: float = 0.0,
    maximum: float | None = None,
    prefer: str = "retry-after",
) -> WaitHint | None:
    if not headers:
        return None

    current = _normalize_now(now)
    lookup = {key.lower(): value for key, value in headers.items()}

    candidates: list[WaitHint] = []

    retry_after_raw = lookup.get("retry-after")
    retry_after_wait = parse_retry_after(retry_after_raw, now=current)
    if retry_after_wait is not None:
        candidates.append(
            WaitHint(
                source="retry-after",
                wait_seconds=retry_after_wait,
                reset_at=current_from_wait(current, retry_after_wait),
                raw_value=retry_after_raw,
            )
        )

    for header_name in (
        "ratelimit-reset-after",
        "x-ratelimit-reset-after",
        "ratelimit-reset",
        "x-ratelimit-reset",
    ):
        raw_value = lookup.get(header_name)
        wait = parse_rate_limit_reset(raw_value, now=current)
        if wait is not None:
            candidates.append(
                WaitHint(
                    source=header_name,
                    wait_seconds=wait,
                    reset_at=current_from_wait(current, wait),
                    raw_value=raw_value,
                )
            )

    if not candidates:
        return None

    preferred = prefer.strip().lower()
    selected = next((item for item in candidates if item.source == preferred), None)
    if selected is None:
        selected = min(candidates, key=lambda item: item.wait_seconds)

    bounded = max(minimum, selected.wait_seconds)
    if maximum is not None:
        bounded = min(maximum, bounded)

    return WaitHint(
        source=selected.source,
        wait_seconds=bounded,
        reset_at=current_from_wait(current, bounded),
        raw_value=selected.raw_value,
    )


def current_from_wait(now: datetime, wait_seconds: float) -> datetime:
    return now + timedelta_seconds(wait_seconds)


def timedelta_seconds(seconds: float):
    from datetime import timedelta

    return timedelta(seconds=seconds)


def _normalize_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(UTC)
    if now.tzinfo is None:
        return now.replace(tzinfo=UTC)
    return now.astimezone(UTC)
