# PROJECT.md (maintained by the agent; AGENTS.md always wins on conflict)

> Example only. A CLI has no browser preview, so the preview is a transcript of
> real commands, real output, and real exit codes. Replace the commands with
> your own.

## Overview
- `acme` is a distributable command-line tool that syncs local directories to a hosted archive. [human]
- Go 1.23, cobra for commands, `goreleaser` for cross-platform builds. [agent]
- Tests: standard `testing` package, table-driven; `go test -race` for the sync loop. [agent]

## Commands
| Purpose | Command | Status (verified / UNVERIFIED / N/A: reason) |
|---|---|---|
| Install | `go mod download` | verified 2026-12-05 |
| Dev run | `go run ./cmd/acme --help` | verified 2026-12-05 |
| Lint | `golangci-lint run` | verified 2026-12-05 |
| Format check | `gofmt -l .` (must print nothing) | verified 2026-12-05 |
| Type check | `go vet ./...` | verified 2026-12-05 |
| Unit tests | `go test ./...` | verified 2026-12-05 |
| Integration / E2E tests | `go test -race -tags=integration ./...` | verified 2026-12-05 |
| Build | `go build -trimpath -ldflags="-s -w" ./cmd/acme` | verified 2026-12-05 |
| Seed demo data | `mkdir -p /tmp/acme-demo && ./acme init /tmp/acme-demo` | verified 2026-12-05 |
| Start preview (0.0.0.0, known port) | N/A: CLI, no listening port; use the transcript below | N/A: no server |
| Benchmark | `go test -bench=. -benchmem ./internal/sync` | verified 2026-12-05 |
| Load test | N/A: no network service; a large-directory test is the closest equivalent | N/A: see benchmark |
| Secret scan | `gitleaks detect --no-banner --redact` | verified 2026-12-05 |
| Dependency vuln scan | `govulncheck ./...` | verified 2026-12-05 |
| Static analysis (SAST) | `gosec ./...` | verified 2026-12-05 |
| Full gate (all that apply, in order) | `make check` | verified 2026-12-05 |

## Preview protocol
Because there is no browser, every change ships with a terminal transcript:
1. `./acme --help` and `./acme sync --help`, showing the changed flags.
2. A real sync against a temporary directory with fake files.
3. A failure case (missing source, bad flag, or permission denied) with the exit code.
4. A second run proving idempotency (no duplicate uploads).
5. Teardown: remove the temporary directory and any local cache.

## Environment notes
- Go version is pinned by `go.mod`; do not upgrade it as part of an unrelated task. [agent]
- Integration tests need a local object-store emulator: `docker compose up -d minio`. [agent]
- Required env var names: `ACME_ENDPOINT`, `ACME_TOKEN`, `ACME_CACHE_DIR`. Never commit values. [agent]
- The release build is CGO-free; cross-compilation must stay CGO-free. [agent]
- The binary must not read a config file from the current directory unless `--config` is passed. [human]

## Targets and constraints (human-provided)
- Startup: `acme --help` under 50 ms on a modern laptop; no network call on startup. [human]
- Throughput: 1,000 small files in under 5 seconds on a local SSD; memory under 64 MB for 100k files. [human]
- Binary size: under 20 MB per platform after stripping. [human]
- Compatibility: macOS (arm64/amd64), Linux (arm64/amd64), Windows (amd64); shell completion for bash and zsh. [human]
- Constraints: no telemetry, no auto-update, no network call unless the user runs a sync command. [human]
- No-go areas: the archive deletion path and credential storage need human review. [human]

## Baseline (known failures before any change)
- 2026-12-05: all unit and race tests pass. [agent]
- 2026-12-05: `govulncheck` reports no called vulnerabilities; one module-level advisory is present but not reachable. [agent]
- 2026-12-05: Windows build is verified in CI only; it has not been run on a real Windows machine in this sandbox. [agent]

## Decisions log
- 2026-12-05: cobra over the standard `flag` package, for nested commands and shell completion. [human]
- 2026-12-05: no config file by default; flags and environment only. [human]
- 2026-12-05: goreleaser produces checksums and a signed manifest; the release workflow is the only publisher. [human]
- 2026-12-05: the cache is content-addressed and safe to delete at any time; document that in `--help`. [agent]
