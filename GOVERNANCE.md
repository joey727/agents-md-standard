# Governance

## The short version

`AGENTS.md` is a **human-owned standard**. AI agents may read it, follow it, and
propose changes. They may never edit it. A single maintainer makes the final
decision, and every change is versioned, checksummed, and recorded in the
changelog.

This is intentional. A standard that agents can rewrite is not a standard.

## Roles

| Role | Who | Can do |
|---|---|---|
| **Maintainer** | [Joey727](https://github.com/Joey727) | Final decision on the standard; merges rule changes; releases |
| **Contributor** | anyone | Propose rule changes, improve docs/site/scripts, report bugs |
| **Adopter** | anyone using the standard | Pin a version, verify the checksum, report problems |

## What may change without a rule-change process

- Documentation, examples, and the site
- Scripts and CI (normal review)
- Typos and formatting **outside** `AGENTS.md`
- Translations of the documentation (clearly marked as unofficial until reviewed)

## Changing the standard

1. **Open a rule-change issue.** State the section, the problem, the exact
   proposed wording, and why the current rule fails. Include a real example if
   you have one.
2. **Discussion.** Give people a reasonable window to respond. Breaking changes
   need more time than clarifications.
3. **Decision.** The maintainer accepts, rejects, or asks for a revision, and
   records the reasoning in the issue.
4. **Pull request.** The maintainer (or a contributor, with the maintainer's
   agreement) opens a PR that updates:
   - `AGENTS.md` (by hand, exactly as agreed),
   - `AGENTS.sha256`,
   - `VERSION` and the version heading in `CHANGELOG.md`,
   - the regenerated `docs/` output (`make build`).
5. **Merge.** CI verifies the checksum, the unit tests, and that the generated
   docs are current. A human merges the change after review.

No agent, bot, or automated tool may perform step 4's edit to `AGENTS.md`. The
humans do it.

## Versioning

The standard uses [semantic versioning](https://semver.org/):

| Change | Version |
|---|---|
| Breaking change to a rule agents must follow; removed section; changed report format | **Major** |
| New rule, new section, new checklist item, stricter default | **Minor** |
| Typo, clarification that does not change meaning, formatting | **Patch** |

Adopters should pin a release and verify `AGENTS.sha256`. Major releases ship
migration notes in the changelog.

## Decision records

Significant choices are recorded in the issue and summarized in
[CHANGELOG.md](CHANGELOG.md). For changes with lasting architectural
consequences, the PR description includes: context, options considered,
decision, and consequences.

## Integrity

- The installer copies `AGENTS.md` read-only where the filesystem allows it, and
  the adoption guide recommends `chmod 444 AGENTS.md`.
- A SHA-256 is published in `AGENTS.sha256` and in every release.
- CODEOWNERS assigns the standard to the maintainer.
- Pre-commit and CI integrity checks fail when `AGENTS.md` and `AGENTS.sha256`
  drift apart.
- The docs site renders the standard from the same file, and CI checks that the
  rendered page is current.

## Security

Security reports follow [SECURITY.md](SECURITY.md). Do not discuss an
unfixed vulnerability in a public issue.

## Changes to this document

This governance document is not the standard. It can be changed by normal pull
request and maintainer review.
