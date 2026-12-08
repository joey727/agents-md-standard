# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

> Example only. The stack and commands are illustrative; replace every row with
> commands you have actually run in your repository. This file is not used to
> build this documentation site.

## Overview
- Customer-facing web app for team workspaces, billing, and a small admin area. [human]
- Next.js 15 (App Router), TypeScript 5, Postgres 16, Prisma 6, pnpm 10, Node 22. [agent]
- Tests: Vitest for units, Playwright for the browser flow, Testing Library for components. [agent]

## Commands
| Purpose | Command | Status (verified / UNVERIFIED / N/A: reason) |
|---|---|---|
| Install | `pnpm install --frozen-lockfile` | verified 2026-12-05 |
| Dev server | `pnpm dev` (port 3000) | verified 2026-12-05 |
| Lint | `pnpm lint` | verified 2026-12-05 |
| Format check | `pnpm format:check` | verified 2026-12-05 |
| Type check | `pnpm typecheck` | verified 2026-12-05 |
| Unit tests | `pnpm test` | verified 2026-12-05 |
| Integration / E2E tests | `pnpm test:e2e` (needs the dev server and seeded DB) | verified 2026-12-05 |
| Build | `pnpm build` | verified 2026-12-05 |
| Seed demo data | `pnpm db:seed` | verified 2026-12-05 |
| Start preview (0.0.0.0, known port) | `pnpm preview --host 127.0.0.1 --port 4173` | verified 2026-12-05 |
| Benchmark | `pnpm bench` | N/A: no hot-path code in this app yet |
| Load test | `k6 run load/smoke.js` | UNVERIFIED: k6 is not installed in the sandbox |
| Secret scan | `gitleaks detect --no-banner --redact` | verified 2026-12-05 |
| Dependency vuln scan | `pnpm audit --prod` | verified 2026-12-05 |
| Static analysis (SAST) | `semgrep ci --config p/typescript` | verified 2026-12-05 |
| Full gate (all that apply, in order) | `pnpm check` | verified 2026-12-05 |

## Environment notes
- Postgres runs via `docker compose up -d db`; it listens on `localhost:5432`. [agent]
- Required env var names: `DATABASE_URL`, `AUTH_SECRET`, `NEXT_PUBLIC_APP_URL`, `STRIPE_SECRET_KEY` (test mode only). Never commit values. [agent]
- `pnpm test:e2e` starts Playwright against the dev server; run `pnpm db:seed` first or the empty-state tests fail. [agent]
- The app has no public preview URL in the sandbox. Use the local URL and a screenshot/transcript in the report. [agent]

## Targets and constraints (human-provided)
- Performance: p95 server response under 300 ms; largest dashboard page under 2.5 s LCP on a mid-range laptop; no unbounded list queries. [human]
- Scale at launch: 50 requests/second sustained, 10k workspaces, 12-month growth to 5x. [human]
- Compliance: GDPR; personal data must stay in the EU region; no real customer data in dev, tests, or previews. [human]
- No-go areas: billing webhooks and the `auth/` directory need human review before merge. [human]

## Baseline (known failures before any change)
- 2026-12-05: all unit tests pass; two Playwright tests are skipped (`@quarantine`) for a known Stripe test-clock issue, tracked in the team backlog. [agent]
- 2026-12-05: `pnpm audit --prod` reports one moderate transitive advisory in `undici`; no direct dependency, no fix available yet. [agent]

## Decisions log
- 2026-12-05: pnpm over npm, because the CI cache and lockfile are already built around it. [human]
- 2026-12-05: Prisma over raw SQL for the first version; revisit if query plans show a bottleneck. [human]
- 2026-12-05: Playwright for the paid flow, Vitest for everything else; do not duplicate the same assertion in both. [agent]
