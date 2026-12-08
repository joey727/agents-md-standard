# 7. Report Format (full template)

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

Finish with a concise report, **scaled to the tier (Section 2.0)**:
- **Tier 1:** Summary, Changes, Verification (one short block), Suggested changes to AGENTS.md (or `none`), Needs Your Decision (or `none`). Fold anything else into one or two lines.
- **Tier 2:** every section below, with Performance & Load and Security Notes kept to a few lines each.
- **Tier 3:** every section in full, with measurements and the completed security checklist.

In all tiers, anything NOT RUN, skipped, substituted, assumed, or found suspicious must still appear. Short is fine; silent is not.

Template (use the parts your tier calls for):

```
## Summary
What changed and why (2-4 sentences).

## Changes
- path/to/file: what changed

## Live Preview & Walkthrough
- Link: <preview URL> (demo login: <test account>), **or** `NONE: <reason>` plus exact run commands and the transcript/screenshots you captured
- Tier: <1 / 2 / 3>, and assumptions made (see 2.1)
- Walkthrough: numbered steps, expected results, before/after
- Teardown/reset: <how>

## Verification
- [x] Lint: passed
- [x] Type check: passed
- [x] Tests: N passed (new: X, updated: Y)
- [x] Build: passed
- [x] Manual/E2E: <what you ran and what you observed>
- [x] Preview driven end-to-end by agent, console/logs clean
- [x] Security: secret scan, dependency scan, static analysis run; findings: <n fixed / n open>
- [x] Security checklist (12.9) completed; negative tests added: <list>
- [ ] <anything NOT run>: <why>

## Performance & Load
- Load profile used: <volume, concurrency, data shape>
- Before vs after: throughput, p50/p95/p99, CPU, memory, DB queries
- Breaking point found: <at what load>
- Not applicable because: <reason>, if skipped

## Risks & Notes
- Assumptions made
- Known limitations or follow-ups
- Anything the reviewer should look at closely

## Security Notes
- Threat model summary (assets, entry points, key threats, mitigations)
- New dependencies added and how each was verified
- Residual risks and accepted risks
- Pre-existing vulnerabilities noticed (severity, location, suggested fix)

## Suggested changes to AGENTS.md
- <rule/section, what is wrong or missing, suggested wording, why>, or `none`. (You do not edit the file; the human decides.)

## Project file
- Created/changed `PROJECT.md`: <what and why>, or `unchanged`

## Needs Your Decision
- Open questions, if any
```

Be honest about gaps. A report that says "not verified: X" is better than one that quietly omits it.

---
