# Modular variant

The monolith at the repository root is **canonical**. This directory is a
derived variant for teams that prefer a smaller always-on core plus reference
modules that an agent loads only when a task needs them.

```text
variants/modular/
├── AGENTS.md            # ~25 KB core: locked rules, principles, workflow, gate
├── AGENTS.sha256        # checksum of the generated core
└── .agents/
    ├── bootstrap.md     # 0.2-0.4: stack detection, commands, PROJECT.md
    ├── code-standards.md
    ├── methodologies.md
    ├── performance.md
    ├── preview.md
    ├── references.md
    ├── report.md
    └── security.md
```

## What changed

Nothing in the standard's meaning. Section numbers, wording, and checklists are
preserved. Long reference sections move into `.agents/` files, and the core
keeps a pointer to each one. The core also adds a short **safety floor** and a
**module map** so an agent that loads no modules still knows the non-negotiables.

| Section | Moved to |
|---|---|
| 0.2-0.4 | `.agents/bootstrap.md` |
| 3.5 | `.agents/performance.md` |
| 3.7 | `.agents/preview.md` |
| 5 | `.agents/code-standards.md` |
| 7 (full template) | `.agents/report.md` (short form stays in the core) |
| 11 | `.agents/methodologies.md` |
| 12 | `.agents/security.md` |
| 13 | `.agents/references.md` |

## Install

From the repository root:

```bash
scripts/install.sh --modular /path/to/your/repo
```

The installer copies `AGENTS.md` and `.agents/` into the target, verifies the
core checksum first, and refuses to overwrite an existing `AGENTS.md` unless you
pass `--force`. It never modifies the source repository.

## Regenerate

Do not edit these files by hand. The variant is generated from the canonical
monolith:

```bash
make build          # regenerate docs/ and variants/modular/
make check          # verify both are current
```

Diff the result before committing. If the monolith changes, the variant must be
regenerated in the same change.
