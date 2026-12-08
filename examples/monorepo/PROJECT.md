# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

> Example only. A monorepo needs one row set per package plus a root gate. The
> commands below are illustrative; replace them with the ones your CI runs.

## Overview
- pnpm workspace with two deployable apps (`apps/web`, `apps/admin`), shared UI and config packages, and one background worker. [human]
- Turborepo for task orchestration and caching; TypeScript everywhere; Node 22. [agent]
- Package manager: pnpm 10. Lockfile: `pnpm-lock.yaml`. Do not introduce npm or yarn. [agent]

## Commands (root)
| Purpose | Command | Status (verified / UNVERIFIED / N/A: reason) |
|---|---|---|
| Install | `pnpm install --frozen-lockfile` | verified 2026-12-05 |
| Lint (all) | `pnpm turbo run lint` | verified 2026-12-05 |
| Format check | `pnpm format:check` | verified 2026-12-05 |
| Type check (all) | `pnpm turbo run typecheck` | verified 2026-12-05 |
| Unit tests (all) | `pnpm turbo run test` | verified 2026-12-05 |
| Affected tests | `pnpm turbo run test --filter=...[HEAD^1]` | verified 2026-12-05 |
| Build (all) | `pnpm turbo run build` | verified 2026-12-05 |
| Start web preview | `pnpm --filter @acme/web preview --host 127.0.0.1 --port 3000` | verified 2026-12-05 |
| Start admin preview | `pnpm --filter @acme/admin preview --host 127.0.0.1 --port 3001` | verified 2026-12-05 |
| Seed demo data | `pnpm --filter @acme/web db:seed` | verified 2026-12-05 |
| Benchmark | `pnpm --filter @acme/web bench` | N/A: no hot-path change expected in this example |
| Load test | `k6 run load/web.js` | UNVERIFIED: k6 is not installed in the sandbox |
| Secret scan | `gitleaks detect --no-banner --redact` | verified 2026-12-05 |
| Dependency vuln scan | `pnpm audit --prod` | verified 2026-12-05 |
| Static analysis (SAST) | `semgrep ci --config p/typescript` | verified 2026-12-05 |
| Full gate (all that apply, in order) | `pnpm turbo run lint typecheck test build` | verified 2026-12-05 |

## Commands (per package)
| Package | Owns | Gate |
|---|---|---|
| `apps/web` | Customer-facing app, checkout, account settings | `pnpm --filter @acme/web check` |
| `apps/admin` | Internal admin, refunds, user lookup | `pnpm --filter @acme/admin check`; human review required for refunds |
| `packages/ui` | Shared components and tokens | `pnpm --filter @acme/ui test` plus a visual check in both apps |
| `packages/config` | ESLint, TypeScript, and Tailwind presets | `pnpm --filter @acme/config test`; changes affect every package |
| `services/worker` | Background email and export jobs | `pnpm --filter @acme/worker test` and a local queue run |

## Environment notes
- `apps/web` and `apps/admin` share a Postgres instance locally; `docker compose up -d db` from the root. [agent]
- Each app has its own `.env.example`; names differ. Read the app's file, not this one, for the full list. [agent]
- Turborepo cache is local only in the sandbox; a cold build is the real measurement. [agent]
- Changes to `packages/config` can invalidate every cache entry; run the full gate, not affected-only tests. [agent]
- `services/worker` needs Redis; `docker compose up -d redis`. [agent]

## Targets and constraints (human-provided)
- Performance: web p95 under 300 ms; admin p95 under 500 ms; worker job p95 under 10 s; no unbounded exports. [human]
- Build: cold CI build under 8 minutes; cache hit rate above 70% on a typical PR. [human]
- Scale: 20k workspaces, 100 requests/second peak, 1 million queued jobs/day. [human]
- Compliance: GDPR; data residency in the EU; no customer data in previews or fixtures. [human]
- Ownership: a change to `packages/ui` or `packages/config` needs the owning team's review. [human]
- No-go areas: checkout, refunds, and auth need human review; never deploy from a task. [human]

## Baseline (known failures before any change)
- 2026-12-05: all gates pass except three pre-existing lint warnings in `packages/ui` (unused exports). Do not fix them as part of an unrelated task. [agent]
- 2026-12-05: `apps/admin` has no E2E test for refunds; a manual walkthrough is required for any refund change. [agent]
- 2026-12-05: cold build takes 7m10s; the 8-minute target has little headroom. [agent]

## Decisions log
- 2026-12-05: one lockfile at the root; no per-package lockfiles. [human]
- 2026-12-05: shared config is a package, not a set of copied dotfiles; a config change is a code change. [human]
- 2026-12-05: affected-only tests are allowed for local iteration, but the full gate runs before merge. [human]
- 2026-12-05: do not split the worker into its own repository yet; revisit when deploy cadence diverges. [human]
