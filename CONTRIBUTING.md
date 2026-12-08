# Contributing

Thanks for helping improve the AGENTS.md Standard. This project is unusual: the
main artifact is a **locked policy document**. The rules for changing it are
deliberate and strict.

## The one rule that matters

`AGENTS.md` is the published standard. It is **read-only for agents** (see
Section 0.0 of the standard itself). Only a human maintainer may change it, by
hand, through the process in [GOVERNANCE.md](GOVERNANCE.md).

Do not open a pull request that edits `AGENTS.md` expecting a normal review.
Open a **rule-change** issue instead.

## Ways to contribute

| You want to… | Do this |
|---|---|
| Fix a typo or clarify a sentence in the standard | Open a **rule-change** issue with the exact wording |
| Add a rule, remove one, or change behavior | Open a **rule-change** issue; see GOVERNANCE.md |
| Improve the docs site, examples, or scripts | Normal pull request |
| Report a security problem | Follow [SECURITY.md](SECURITY.md), not a public issue |
| Report a bug in the installer or site | Bug report issue or pull request |

## Development

The docs site is static HTML/CSS/JS with **no build dependencies**. Python 3 is
used only for the generator and validation scripts, all with the standard
library.

```bash
make build      # generate docs/ and variants/modular/
make gate       # lint, tests, site/link/integrity checks, HTTP smoke test
make serve      # preview at http://localhost:8000
make test       # unit tests for the scripts
```

Requirements:

- Python 3.9+ (standard library only)
- `git`
- No npm, pip, or network access required to build or check

### Repository layout

- `site/` — the source of the docs site (layout, pages, assets)
- `docs/` — generated site served by GitHub Pages. **Do not edit by hand**;
  edit `site/` and run `make build`.
- `AGENTS.md` — the locked standard, copied verbatim
- `scripts/` — build, publish, and validation scripts
- `examples/` — filled-in `PROJECT.md` files

### Before you open a pull request

1. Run `make gate`. It must pass.
2. Read your diff. No unrelated files, generated junk, secrets, or personal data.
3. Keep commits focused and use `type(scope): imperative summary` messages.
4. Fill in the pull-request template, including the verification report.

## Contribution license

By contributing, you agree that:

- code, scripts, and configuration you contribute are licensed under the
  [MIT License](LICENSE), and
- prose and documentation you contribute are licensed under
  [CC BY 4.0](LICENSE-docs).

You confirm you have the right to license the contribution this way.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
