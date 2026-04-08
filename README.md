# ratelimit-hints

Parse `Retry-After`, `RateLimit-Reset`, and `X-RateLimit-*` headers into one normalized wait hint.

## Why

Different APIs expose rate-limit timing in different ways:

- `Retry-After: 30`
- `Retry-After: Wed, 08 Apr 2026 17:02:00 GMT`
- `RateLimit-Reset: 30`
- `X-RateLimit-Reset: 1775667720`
- `RateLimit-Reset-After: 15`

`ratelimit-hints` gives you one tiny dependency-free parser for those headers so your retry or throttling code can stay simple.

## MVP

This first release focuses on one thing: turning common rate-limit headers into a single `WaitHint` value.

Included:

- parse `Retry-After` seconds and HTTP-date forms
- parse `RateLimit-Reset` and `X-RateLimit-Reset`
- parse `RateLimit-Reset-After` and `X-RateLimit-Reset-After`
- choose a preferred header or fall back to the shortest available wait
- clamp waits with `minimum` and `maximum`
- zero runtime dependencies

## Install

```bash
pip install ratelimit-hints
```

## Quick start

```python
from ratelimit_hints import get_wait_hint

headers = {
    "Retry-After": "120",
    "X-RateLimit-Reset": "1775667720",
}

hint = get_wait_hint(headers)

if hint:
    print(hint.source)       # retry-after
    print(hint.wait_seconds) # 120.0
```

## API

### `parse_retry_after(value, *, now=None)`

Returns `float | None`.

- numeric values are treated as delta seconds
- HTTP-date values are converted into seconds from `now`
- invalid values return `None`

### `parse_rate_limit_reset(value, *, now=None, unix_threshold=1_000_000_000)`

Returns `float | None`.

- small numeric values are treated as delta seconds
- large future values are treated as Unix timestamps
- invalid values return `None`

### `get_wait_hint(headers, *, now=None, minimum=0.0, maximum=None, prefer="retry-after")`

Returns `WaitHint | None`.

`WaitHint` fields:

- `source`: normalized header name that won
- `wait_seconds`: bounded wait value in seconds
- `reset_at`: UTC datetime calculated from `wait_seconds`
- `raw_value`: original header value

## DX notes

- Accepts any mapping-like `headers` object
- Works well with `requests`, `httpx`, `aiohttp`, and plain dictionaries
- Keeps policy separate from transport: parse here, sleep elsewhere

## README structure

This repository intentionally keeps the package tiny:

1. problem statement
2. install
3. quick start
4. API reference
5. development
6. limitations

## Architecture

```text
src/ratelimit_hints/
  __init__.py
  core.py
tests/
  test_core.py
.github/workflows/
  ci.yml
```

- `core.py` contains all public behavior
- no optional plugins, adapters, or background magic in v0.1.0

## Release checklist

- [x] package name chosen
- [x] MVP defined and implemented
- [x] public API documented
- [x] tests added
- [x] GitHub Actions CI added
- [x] README written in English
- [x] limitations documented

## Development

```bash
python -m venv .venv
. .venv/bin/activate
pip install -U pip pytest build
PYTHONPATH=src pytest
python -m build
```

## Limitations

- Header semantics vary by provider; `RateLimit-Reset` may be delta seconds or Unix time, so the package uses a simple numeric heuristic.
- The package does not perform retries or sleeping for you.
- No async-specific helpers yet.
- Real-world provider integration has not been validated beyond unit tests in this release.

## License

MIT
