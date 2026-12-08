# Examples

Four illustrative `PROJECT.md` files for common repository shapes:

| Example | Stack | What it demonstrates |
|---|---|---|
| [`web-app/PROJECT.md`](web-app/PROJECT.md) | Next.js + Postgres | migrations, seeds, browser preview, GDPR constraints |
| [`api/PROJECT.md`](api/PROJECT.md) | FastAPI + Redis | contract tests, queue bounds, load targets, negative auth tests |
| [`monorepo/PROJECT.md`](monorepo/PROJECT.md) | pnpm + Turborepo | per-package rows, affected-only tests, ownership boundaries |
| [`cli/PROJECT.md`](cli/PROJECT.md) | Go + cobra | terminal transcripts, exit codes, cross-platform builds |

These are **not** runnable projects. They are examples of the file the agent
maintains: facts, commands it has actually run, dated evidence, targets, and a
decisions log. Replace every command with your own and mark anything you could
not run as `UNVERIFIED` with the reason.

Start from [`PROJECT.template.md`](../PROJECT.template.md), not from these files.
