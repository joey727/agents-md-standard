# Changelog

All notable changes to the AGENTS.md Standard are documented here. The format is
based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
project follows [semantic versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-12-08

The first public release.

### Added

- The standard itself (`AGENTS.md`, 14 sections, 0-13):
  - a hard lock that makes the standard read-only for agents, with a separate
    agent-maintained `PROJECT.md` for repository facts;
  - a bootstrap procedure that detects the stack from evidence and records a
    verified baseline;
  - three risk tiers, so a typo fix does not get a load test;
  - an eight-phase workflow: clarify, explore, plan, test-first, implement,
    verify, review, report;
  - a verification gate: lint, type check, tests, build, behavioral checks, and
    security;
  - a required live preview and walkthrough for every visible change;
  - performance and load rules with a hard gate for high-throughput systems;
  - a debugging protocol with a stop-loss rule;
  - code standards written from first principles;
  - explicit ask-first and never boundaries;
  - a scaled end-of-task report format;
  - a multi-agent review and handoff protocol;
  - a definition of done;
  - a security section covering injection, supply chain, auth, secrets,
    application hardening, infrastructure, negative tests, prompt injection,
    and incident readiness;
  - an engineering reference library with tie-break rules.
- `PROJECT.template.md`, the per-repository companion file.
- `REVIEW-PROMPT.md` for an independent, fresh-context review.
- A dependency-free docs site with the full standard rendered as HTML.
- `scripts/install.sh` with checksum verification and a `--modular` variant.
- An optional modular variant that splits the standard into load-on-demand
  modules for smaller context budgets.
- Examples of filled-in `PROJECT.md` files.
- CI: integrity check, unit tests, site/link/anchor checks, HTTP smoke test,
  Markdown structure check, and release assets.
- A pre-commit hook that blocks accidental edits to the standard.

### Security

- Published `AGENTS.sha256` so adopters can verify their copy.
- Pre-commit and CI integrity checks fail if `AGENTS.md` and `AGENTS.sha256`
  drift apart.

[Unreleased]: https://github.com/Joey727/agents-md-standard/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Joey727/agents-md-standard/releases/tag/v1.0.0
