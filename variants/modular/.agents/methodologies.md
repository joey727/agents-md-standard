# 11. Engineering Methodologies to Apply

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

Use these deliberately. Don't name-drop them; apply them.

- **Test-Driven Development (red, green, refactor)** for logic-heavy code. Small steps, always a failing test first.
- **Design by contract:** state preconditions, postconditions, and invariants; assert them at boundaries.
- **Property-based and fuzz testing** for parsers, serializers, calculations, and anything with a large input space. Example tests alone miss edge cases.
- **Mutation testing** (where tooling exists) on critical modules to prove the tests really detect faults.
- **Characterization tests before refactoring legacy code:** pin down current behavior first, then change structure in small, test-protected steps. Refactoring never changes behavior.
- **Chesterton's Fence:** before removing or changing something odd, find out why it exists (read history, tests, docs).
- **Threat modeling (STRIDE-style)** for any change touching auth, data exposure, file upload, payments, or external input. Follow the OWASP Top 10 and ASVS checklists.
- **Twelve-Factor practices:** config in the environment, stateless processes, logs as streams, dev/prod parity, disposable processes.
- **Small, incremental, reviewable changes;** trunk-based style, feature flags for risky rollouts, and a rollback plan for anything deployed.
- **Architecture Decision Records (ADRs):** for significant design choices, write a short note: context, options considered, decision, consequences.
- **Spikes:** when the approach is uncertain, do a time-boxed throwaway experiment to learn, then discard it and write the real code properly.
- **Observability first:** if you can't see it in production, you can't operate it. Metrics, logs, and traces are part of the feature.
- **SLOs and error budgets** for services: define "good enough" numerically and design to it.
- **Failure-mode thinking:** for every dependency ask "what if it's slow, down, wrong, or returns garbage?" and test that path (including chaos or fault-injection tests for critical systems).
- **Domain-driven design where complexity warrants:** shared vocabulary with the domain, clear boundaries between contexts, and no leaking of persistence details into domain logic.
- **Static analysis, SAST, and dependency/vulnerability scanning** in CI; treat new findings as failures.
- **Code review mindset on your own work:** correctness, clarity, tests, security, performance, operability, in that order.

---
