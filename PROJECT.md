# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

## Overview

- A public, versioned standard for how AI coding agents plan, build, verify, and
  report software changes, plus a dependency-free documentation site.  [human]
- Static HTML/CSS/JS site generated from `site/` by Python standard-library
  scripts; no npm, pip, or build framework.  [agent]

## Commands

| Purpose | Command | Status |
|---|---|---|
| Install (no dependencies) | `python3 --version` (3.9+) | verified 2026-12-05 |
| Build site | `make build` | verified 2026-12-08 |
| Dev server | `make serve` (http://localhost:8000) | verified 2026-12-05 |
| Lint | `make lint` (Python compile, shell syntax, secret scan) | verified 2026-12-08 |
| Format check | N/A: no formatter; generated HTML is deterministic | N/A: no formatter |
| Type check | N/A: Python scripts are standard-library and untyped by policy | N/A: no type checker |
| Unit tests | `make test` (stdlib `unittest`) | verified 2026-12-08 |
| Integration / E2E tests | `make smoke` (serves `docs/` over loopback and fetches every page) | verified 2026-12-08 |
| Build | `make build` | verified 2026-12-08 |
| Seed demo data | N/A: static site, no data store | N/A: no data store |
| Start preview (0.0.0.0, known port) | `make serve` (port 8000) | verified 2026-12-05 |
| Benchmark | N/A: no hot path; site is static | N/A: no runtime |
| Load test | N/A: static files served by GitHub Pages | N/A: no runtime |
| Secret scan | `make secrets` (`scripts/check_secrets.py`; no network) | verified 2026-12-08 |
| Dependency vuln scan | N/A: zero runtime dependencies | N/A: no dependencies |
| Static analysis (SAST) | `make check` (HTML structure, links, anchors, metadata, checksums) | verified 2026-12-08 |
| Full gate | `make gate` (lint, tests, checks, HTTP smoke test) | verified 2026-12-08 |

## Environment notes

- Python 3.9+ standard library only. No network needed to build or check.
- The site is served by GitHub Pages from the `/docs` folder on `main`.
- `AGENTS.md` is the published standard and is locked; it is copied verbatim
  from the canonical source and pinned in `AGENTS.sha256`.
- `docs/` is generated. Edit `site/` and run `make build`.
- Publishing requires `gh` with `repo` and `workflow` scopes.

## Targets and constraints (human-provided)

- The README stays minimal; all diagrams, animation, and media live on the docs
  site.  [human]
- The standard text is CC BY 4.0; code is MIT.  [human]

## Baseline (known failures before any change)

- None. Initial import; `make check` green on 2026-12-05.  [agent]

## Decisions log

- 2026-12-05: Ship a handwritten static site instead of MkDocs/Astro so the
  repository has zero build dependencies and can be verified offline.  [human]
- 2026-12-05: Keep the monolith canonical and generate the modular variant from
  it, so there is one source of truth.  [agent]
- 2026-12-05: Use GitHub Pages branch deployment from `/docs`; no Pages build
  action, so the served files are exactly the reviewed files.  [agent]
- 2026-12-08: Replace the dark blueprint/gradient presentation with a
  light-first editorial documentation system: off-white canvas, near-black
  text, one blue accent, thin rules, and HTML/CSS diagrams instead of
  decorative workflow SVGs. Keep the static build and all existing content.  [human]
- 2026-12-09: Replace the checkmark tile with a monochrome markdown hash that
  reads as a heading beside the wordmark ("# AGENTS.md Standard"): ink, no tile,
  no blue. The favicon sets the same hash on a paper chip so it stays legible in
  light and dark browser chrome; the social preview is regenerated to match.  [human]
- 2026-12-09: Make the eight workflow frames real tabs instead of a static
  board, so the selected-frame styling is honest: click or use arrow keys to
  inspect each phase, with Verify selected by default. Tapping a frame scrolls
  the detail panel into view when it would otherwise be off-screen.  [agent]
- 2026-12-09: Give the desktop "On this page" column its own scroll area
  (bounded by the viewport) so long documents expose every entry instead of
  clipping the lower sections. The column follows the active section while the
  reader scrolls, keeping the current entry in view.  [agent]
