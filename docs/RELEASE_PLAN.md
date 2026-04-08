# Release plan

## Chosen stack
Python

## Chosen package idea
`ratelimit-hints` — a tiny dependency-free utility that normalizes common API rate-limit headers into a single wait hint.

## Why this idea
Many APIs expose retry timing differently (`Retry-After`, `RateLimit-Reset`, `X-RateLimit-Reset`, provider-specific variants). The MVP solves one concrete pain point without trying to become a full retry framework.

## MVP
- Parse `Retry-After` as seconds or HTTP-date
- Parse `RateLimit-Reset` / `X-RateLimit-Reset`
- Parse `RateLimit-Reset-After` / `X-RateLimit-Reset-After`
- Return one normalized `WaitHint`
- Unit tests
- README
- GitHub Actions CI

## Release checklist
- [x] Idea selected
- [x] API shape defined
- [x] Architecture defined
- [x] Code implemented
- [x] Tests implemented
- [x] README written in English
- [x] CI prepared
- [x] Acceptance notes written
- [x] Repository ready for publication
