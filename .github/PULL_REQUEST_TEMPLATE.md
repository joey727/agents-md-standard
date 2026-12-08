# Pull request

## Summary

<!-- What changed, for whom, and why. Two or three sentences. -->

## Tier

<!-- Section 2.0 of AGENTS.md. If unsure, take the higher tier. -->

- [ ] Tier 1: small, local, low-risk
- [ ] Tier 2: feature, endpoint, schema, or cross-module change
- [ ] Tier 3: auth, payments, PII, hot path, infrastructure, or migration

## Verification

<!-- Paste the commands you ran and the result. Do not check a box you did not run. -->

- [ ] `make gate` passes
- [ ] The changed behavior was run end-to-end
- [ ] New or changed tests can fail (I saw them fail before the fix)
- [ ] Security checks run; findings are fixed or reported
- [ ] `AGENTS.md` is unchanged (or the checksum and this PR explain why it changed)

## Preview

<!-- Link, commands, transcript, or screenshots. Tier 1 may be a short transcript. -->

## Risks and gaps

<!-- Anything NOT RUN, skipped, assumed, or uncertain. "None" is a valid answer. -->

## Checklist

- [ ] The diff contains only changes that serve this task
- [ ] No secrets, real personal data, debug output, or unrelated files
- [ ] Docs and `PROJECT.md` are current
- [ ] I read the full diff before opening this PR
