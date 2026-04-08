from datetime import UTC, datetime

from ratelimit_hints import get_wait_hint, parse_rate_limit_reset, parse_retry_after


NOW = datetime(2026, 4, 8, 17, 0, tzinfo=UTC)


def test_parse_retry_after_seconds():
    assert parse_retry_after("120", now=NOW) == 120.0


def test_parse_retry_after_http_date():
    value = "Wed, 08 Apr 2026 17:02:00 GMT"
    assert parse_retry_after(value, now=NOW) == 120.0


def test_parse_retry_after_invalid_returns_none():
    assert parse_retry_after("soon", now=NOW) is None


def test_parse_ratelimit_reset_treats_small_numbers_as_delta_seconds():
    assert parse_rate_limit_reset("30", now=NOW) == 30.0


def test_parse_ratelimit_reset_treats_large_future_numbers_as_unix_timestamp():
    future_ts = int(NOW.timestamp()) + 45
    assert parse_rate_limit_reset(str(future_ts), now=NOW) == 45.0


def test_get_wait_hint_prefers_retry_after_when_available():
    hint = get_wait_hint(
        {
            "Retry-After": "60",
            "RateLimit-Reset": "120",
        },
        now=NOW,
    )
    assert hint is not None
    assert hint.source == "retry-after"
    assert hint.wait_seconds == 60.0


def test_get_wait_hint_uses_shortest_when_preferred_header_missing():
    hint = get_wait_hint(
        {
            "RateLimit-Reset": "120",
            "X-RateLimit-Reset-After": "15",
        },
        now=NOW,
        prefer="missing-header",
    )
    assert hint is not None
    assert hint.source == "x-ratelimit-reset-after"
    assert hint.wait_seconds == 15.0


def test_get_wait_hint_applies_bounds():
    hint = get_wait_hint({"Retry-After": "600"}, now=NOW, maximum=60)
    assert hint is not None
    assert hint.wait_seconds == 60.0
