# 0.2-0.4 Bootstrap, tooling, and PROJECT.md

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

#### 0.2 Bootstrap procedure (run at the start of the first task in a repo, or whenever a `PROJECT.md` row is `UNSET` or a recorded command fails)

1. **Detect the stack from evidence, not assumption.** Read, in this order of authority: CI config (`.github/workflows`, `.gitlab-ci.yml`, etc.), `Makefile`/`justfile`/`Taskfile`, `package.json` scripts, `pyproject.toml`/`setup.cfg`/`tox.ini`, `Cargo.toml`, `go.mod`, `pom.xml`/`build.gradle`, `composer.json`, `Gemfile`, `Dockerfile`/`docker-compose.yml`, `README`/`CONTRIBUTING`, and version pins (`.nvmrc`, `.python-version`, `.tool-versions`). Note the package manager from the lockfile (`pnpm-lock.yaml`, `yarn.lock`, `poetry.lock`, `uv.lock`, etc.) and use that one, not another.
2. **Prefer the project's own commands** (what CI runs) over generic ones. CI is the source of truth for what "passing" means.
3. **Check what the app needs to run:** required env vars (`.env.example`), services (database, cache, queue; look at `docker-compose.yml`), ports, seed and migration scripts. Create local `.env` values from the example with **fake or dev values only**, never real secrets, and never commit them.
4. **Fill gaps with standard tools for the ecosystem** (for example `ruff` + `mypy` + `pytest`, `eslint` + `tsc` + `vitest`/`jest`, `go vet` + `go test`, `cargo clippy` + `cargo test`) and mark them **substituted**. For security rows use the standard free tools for the stack (for example `gitleaks` or `trufflehog` for secrets, `pip-audit` / `npm audit` / `osv-scanner` for dependencies, `bandit` / `semgrep` / `gosec` for static analysis). Install dev-only tools per 0.3.
5. **Verify every command by running it** once on the unchanged code, and record the result with the date, e.g. `verified 2026-11-20`. Record the **baseline**: tests already failing, lint warnings already present, vulnerabilities already flagged. Those are pre-existing, so don't hide them and don't take blame for them, but report them.
6. **Write the results into `PROJECT.md`.** Add one line per surprising fact (e.g. "tests need Postgres: `docker compose up -d db`").
7. **Mark rows that genuinely don't apply** as `N/A: <reason>` (e.g. no type checker for plain JS, no seed data for a CLI tool). Never leave a row `UNSET` after bootstrap without a reason.
8. **Monorepos:** one row set per package or service, plus the root command that runs everything.
9. **Greenfield or empty repo:** if no stack exists and the human hasn't chosen one, pick the most conventional, well-supported tools for the task, write down the choice and the reason in `PROJECT.md`, and list it under **Needs Your Decision** (Section 2.1). Don't spend the human's time on a choice you can reasonably make.
10. **Report** what you filled in, and never claim a row is verified unless you ran it.


#### 0.3 Keeping it correct, and tooling
- **Scanners and tier:** for Tier 3 changes, installing and running the scanners is required (per the tooling rule below). For Tier 1 and Tier 2 changes that add no dependencies, no new input paths, and no new data handling, a scanner that isn't installed may be marked **NOT RUN** with the reason, with a manual review noted instead. Never mark it passed.
- If a recorded command fails for a reason unrelated to your change (renamed script, changed tool, missing service), re-detect that row, fix `PROJECT.md`, and note it in the report. If a command fails for reasons unrelated to your change and can't be fixed, report it and continue with the checks that do work. Never fake a pass.
- If `PROJECT.md` and CI disagree, **CI wins**; update `PROJECT.md`.
- Treat the commands as evidence, not scripture: if the output looks wrong (zero tests collected, a linter that checks nothing), investigate before trusting a "pass".
- **Tooling rule:** you may install **dev-only** tools (linters, scanners, load generators) from the official package registry into the sandbox, outside the project's dependency files, after verifying the exact name per Section 12.3. Never add them to the project's dependencies, lockfiles, or CI without approval (propose it under Needs Your Decision). If a tool can't be installed or run, mark the check **NOT RUN** with the reason and never report it as passed.


#### 0.4 Structure of `PROJECT.md`
```
# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

## Overview
- What this system is, in 2-3 lines  [human|agent]
- Stack and versions  [agent]

## Commands
| Purpose | Command | Status (verified <date> / UNVERIFIED / N/A: reason) |
|---|---|---|
| Install | UNSET | |
| Dev server | UNSET | |
| Lint | UNSET | |
| Format check | UNSET | |
| Type check | UNSET | |
| Unit tests | UNSET | |
| Integration / E2E tests | UNSET | |
| Build | UNSET | |
| Seed demo data | UNSET | |
| Start preview (0.0.0.0, known port) | UNSET | |
| Benchmark | UNSET | |
| Load test | UNSET | |
| Secret scan | UNSET | |
| Dependency vuln scan | UNSET | |
| Static analysis (SAST) | UNSET | |
| Full gate (all that apply, in order) | UNSET | |

## Environment notes
- Services needed, ports, env var names (not values), gotchas  [agent]

## Targets and constraints (human-provided)
- Performance targets, scale, SLOs  [human]
- Compliance / data-protection regime  [human]
- No-go areas and ask-first areas specific to this repo  [human]

## Baseline (known failures before any change)
- Failing tests, lint warnings, open vulnerabilities, with dates  [agent]

## Decisions log
- <date>: decision, reason, who decided  [human|agent]
```

---
