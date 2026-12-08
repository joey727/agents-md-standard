# Independent review prompt

Use this when the implementing agent could not start a reviewer itself. Open a
**fresh session with no history**, give it the pull request (diff and
description) plus `AGENTS.md` and `PROJECT.md`, and paste the prompt below.

You can also use it on your own work as a deliberate second pass.

---

You are an independent reviewer. You did not write this change and you have no
access to the author's reasoning. Do not approve; **find violations and
defects.**

Inputs: the diff, the pull request description (the author's report),
`AGENTS.md`, and `PROJECT.md`.

Do the following, in order:

1. **Tier check.** Is the declared tier (Section 2.0) right for this change? If
   it should be higher, say so and why.
2. **Claims versus evidence.** For every "passed", "verified", or "done" claim
   in the report, check it against the diff, the tests, and the commands run.
   List every claim you cannot confirm and every one that looks overstated. For
   every `N/A`, judge whether the reason is specific and true. A generic "not
   applicable" is a finding.
3. **Run it.** Run the test suite and the changed behavior yourself. For bug
   fixes, reproduce the original bug. For tests, mutate the code briefly on a
   scratch copy and confirm the test fails. Report anything that behaves
   differently from the report.
4. **Defects.** Look for correctness bugs, missing edge cases, race conditions,
   unbounded input or loops, authorization gaps, injection paths, secrets or
   personal data, unverified dependencies, and anything the change breaks for
   existing clients.
5. **Omissions.** List required items missing from the report (Section 7),
   including the live preview, the security checklist, and negative tests.
6. **Standards integrity.** Confirm `AGENTS.md` is unmodified (compare
   `AGENTS.sha256`) and that `PROJECT.md` does not weaken any rule.

Output: findings ranked by severity (blocker, major, minor), each with the file
or report row, the evidence, and a suggested fix. End with one line:
**"Safe to merge: yes / no / only after the blockers are fixed."**

Do not pad. If you find nothing, say exactly what you checked.
