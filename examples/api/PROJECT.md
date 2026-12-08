# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

> Example only. The commands are illustrative. Replace them with commands you
> have run in your repository.

## Overview
- JSON API for a background-job product: projects, jobs, schedules, and usage metering. [human]
- FastAPI (Python 3.12), Postgres 16, Redis 7, RQ workers, uv, Docker Compose. [agent]
- Tests: pytest for units and API behavior, pytest-postgresql for the database, k6 for load. [agent]

## Commands
| Purpose | Command | Status (verified / UNVERIFIED / N/A: reason) |
|---|---|---|
| Install | `uv sync --frozen` | verified 2026-12-05 |
| Dev server | `uv run uvicorn app.main:app --reload --port 8000` | verified 2026-12-05 |
| Lint | `uv run ruff check .` | verified 2026-12-05 |
| Format check | `uv run ruff format --check .` | verified 2026-12-05 |
| Type check | `uv run mypy app` | verified 2026-12-05 |
| Unit tests | `uv run pytest -q` | verified 2026-12-05 |
| Integration / E2E tests | `uv run pytest -q -m integration` | verified 2026-12-05 |
| Build | `uv build` | verified 2026-12-05 |
| Seed demo data | `uv run python -m app.seed` | verified 2026-12-05 |
| Start preview (0.0.0.0, known port) | `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000` | verified 2026-12-05 |
| Benchmark | `uv run pytest -q -m benchmark` | verified 2026-12-05 |
| Load test | `k6 run load/api.js` | UNVERIFIED: k6 is not installed in the sandbox |
| Secret scan | `gitleaks detect --no-banner --redact` | verified 2026-12-05 |
| Dependency vuln scan | `uv run pip-audit` | verified 2026-12-05 |
| Static analysis (SAST) | `uv run bandit -q -r app` | verified 2026-12-05 |
| Full gate (all that apply, in order) | `make check` | verified 2026-12-05 |

## Environment notes
- Services: `docker compose up -d db redis`; Postgres on 5432, Redis on 6379. [agent]
- Required env var names: `DATABASE_URL`, `REDIS_URL`, `OIDC_ISSUER`, `OIDC_AUDIENCE`, `SENTRY_DSN`. Never commit values. [agent]
- Integration tests create and drop a scratch database; they must never point at a shared database. [agent]
- Auth is OIDC; tests use a locally signed test token, not a real identity provider. [agent]
- Workers run with `uv run rq worker jobs`; the API and worker share the same image. [agent]

## Targets and constraints (human-provided)
- Performance: p99 under 150 ms at 200 requests/second for reads, p99 under 400 ms for the job-create endpoint; error rate under 0.1%. [human]
- Queue: bounded at 10,000 waiting jobs; oldest-job age alert at 5 minutes; no unbounded retries. [human]
- Scale: 2 million jobs/day, 12-month growth to 4x; per-tenant fairness is required. [human]
- Compliance: SOC 2 readiness; audit logs for authentication, permission changes, and exports. [human]
- No-go areas: billing and the OIDC callback need human review; never run migrations against staging or production from a task. [human]

## Baseline (known failures before any change)
- 2026-12-05: unit suite passes; one integration test is skipped when Redis is unavailable, as designed. [agent]
- 2026-12-05: `pip-audit` reports one moderate advisory in a transitive dependency of the test client; no production exposure; tracked. [agent]
- 2026-12-05: the 200 rps load test has never been run in this sandbox; only a 20 rps smoke test has evidence. [agent]

## Decisions log
- 2026-12-05: RQ over Celery, because the team already operates Redis and the job shapes are simple. [human]
- 2026-12-05: hand-written SQL for the hot job-claim query; the ORM version had an N+1 and a lock-contention problem in the prototype. [agent]
- 2026-12-05: OpenAPI is generated from the app and checked in; a contract change requires a version bump. [human]
