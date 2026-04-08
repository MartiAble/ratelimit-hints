# Acceptance

## Repository structure check
- [x] `pyproject.toml`
- [x] `src/ratelimit_hints/__init__.py`
- [x] `src/ratelimit_hints/core.py`
- [x] `tests/test_core.py`
- [x] `README.md`
- [x] `LICENSE`
- [x] `.github/workflows/ci.yml`

## Verified locally
- [x] Unit tests passed (`8 passed`)
- [x] Source distribution built
- [x] Wheel built

## Limitations
- `RateLimit-Reset` is not perfectly standardized across providers; the package uses a pragmatic heuristic to distinguish delta seconds from Unix timestamps.
- Only unit tests were run; no live provider integration tests were executed.
- No built-in retry loop, sleep helper, async adapter, or client middleware in v0.1.0.

## Unverified runtime assumptions
- Assumes Python 3.9+ behavior consistent with local Python 3.12 verification.
- Assumes GitHub Actions matrix will pass on clean hosted runners; CI was prepared but not executed before publication.
