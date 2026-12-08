# 5. Code Standards

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

## 5.1 Write it the way a skilled human would write it by hand
Write code from first principles, not by pattern-matching boilerplate or pasting plausible-looking snippets.

1. **Understand the problem before the solution.** Write down the inputs, outputs, invariants, constraints, and failure modes in plain language. If you can't explain what the code must do in a few sentences, you aren't ready to write it.
2. **Model the data first.** Get the data structures and their relationships right; the algorithms usually follow. Pick structures for the access patterns you actually have.
3. **Solve the specific problem.** Start with the simplest straightforward solution that is correct. Add generality only when a second real use case demands it (YAGNI; rule of three).
4. **Work it through by hand.** Trace the logic on a small concrete example, including a boundary case, before and after writing it. Make sure you can explain *why* each line exists.
5. **Write it top-down, in layers.** Start with the high-level steps in clear, named functions, then fill in the details. Code should read like a well-edited explanation.
6. **Prefer boring, proven techniques.** Use the language's standard library and idioms. No clever tricks, speculative abstractions, needless design patterns, or metaprogramming to show off.
7. **Deep modules, simple interfaces.** A module should hide real complexity behind a small, obvious interface. Avoid many shallow classes and pass-through layers.
8. **Names carry meaning.** Name things for what they represent in the domain, not their type or implementation. If a name needs a comment to explain it, rename it.
9. **Make illegal states unrepresentable** where the language allows (types, enums, constructors that validate). Make invalid input fail early and clearly.
10. **Read it back as a reviewer.** Would a new teammate understand this in one pass? Could a simpler version do the same job? If so, simplify.
11. **Don't paste what you don't understand.** If you can't explain every line, rewrite or research until you can. Never rely on an API behavior you haven't confirmed in the docs or by running it.
12. **Consistency beats personal taste.** Follow the codebase's existing conventions even where you'd choose differently.

## 5.2 General standards

- **Readability over cleverness.** Clear names, small functions, early returns, shallow nesting.
- **One responsibility** per function and module. Keep side effects at the edges.
- **Explicit types and contracts** at module boundaries. Validate at the boundary, trust inside.
- **Errors:** use specific error types and messages that state what failed and what to do. Never swallow exceptions silently.
- **Comments explain *why*, not *what*.** Update or remove comments that no longer match the code.
- **Config over constants.** Nothing environment-specific is hardcoded.
- **Backwards compatibility:** don't break public APIs, DB schemas, or file formats without an explicit migration path and user approval.
- **Dependencies:** prefer the standard library and existing project dependencies.
- **Docs:** update README, API docs, and changelogs when behavior, setup, or interfaces change.

---
