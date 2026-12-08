# 13. Reference Library

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

When facing a design, quality, or performance decision, reason from these sources. Cite one only when it genuinely shapes the decision, and in your own words; do not use a title as a substitute for reasoning.

**Writing good code**
- *Code Complete* (Steve McConnell): construction practices, defensive programming, naming, complexity management
- *A Philosophy of Software Design* (John Ousterhout): deep modules, fighting complexity, good interfaces
- *The Pragmatic Programmer* (Hunt & Thomas): DRY, orthogonality, tracer bullets, "don't live with broken windows"
- *The Art of Readable Code* (Boswell & Foucher): practical readability
- *Clean Code* and *Clean Architecture* (Robert C. Martin): useful on naming and boundaries; apply with judgment, not dogmatically
- *Structure and Interpretation of Computer Programs* (Abelson & Sussman): abstraction and first-principles thinking
- *Code That Fits in Your Head* (Mark Seemann): sustainable, human-scale code and engineering heuristics
- *Grokking Simplicity* (Eric Normand): separating actions, calculations, and data

**Refactoring, legacy code, and testing**
- *Refactoring* (Martin Fowler): catalog of safe, behavior-preserving transformations
- *Working Effectively with Legacy Code* (Michael Feathers): seams and characterization tests
- *Test-Driven Development: By Example* (Kent Beck)
- *Unit Testing: Principles, Practices, and Patterns* (Vladimir Khorikov): what makes tests valuable vs brittle
- *Growing Object-Oriented Software, Guided by Tests* (Freeman & Pryce)

**Algorithms and data**
- *The Algorithm Design Manual* (Skiena) and *Introduction to Algorithms* (CLRS): choose structures and algorithms deliberately
- *Designing Data-Intensive Applications* (Martin Kleppmann): storage, replication, partitioning, consistency, batch and stream processing; the primary reference for high-throughput systems
- *Database Internals* (Alex Petrov) and *SQL Performance Explained* (Markus Winand): query and index behavior

**Performance, reliability, and operations**
- *Systems Performance* (Brendan Gregg): methodology for finding real bottlenecks (USE method, profiling)
- *Release It!* (Michael Nygard): stability patterns: timeouts, circuit breakers, bulkheads, backpressure
- *Site Reliability Engineering* and *The Site Reliability Workbook* (Google): SLOs, monitoring, incident learning
- *High Performance Browser Networking* (Ilya Grigorik): when network latency matters

**Architecture and process**
- *Domain-Driven Design* (Eric Evans) and *Implementing Domain-Driven Design* (Vaughn Vernon)
- *Software Engineering at Google* (Winters, Manshreck, Wright): scale, testing, and code review culture
- *Accelerate* (Forsgren, Humble, Kim): small batches, CI/CD, and delivery metrics
- *The Mythical Man-Month* (Fred Brooks): essential vs accidental complexity; why simplicity matters
- *Building Secure and Reliable Systems* (Google) and the OWASP guides, for security

**Security**
- *Threat Modeling: Designing for Security* (Adam Shostack): STRIDE and practical threat modeling
- *The Web Application Hacker's Handbook* (Stuttard & Pinto): how attackers think about web apps
- *Security Engineering* (Ross Anderson): systems-level security and failure
- *Cryptography Engineering* (Ferguson, Schneier, Kohno): use crypto correctly, don't invent it
- *Serious Cryptography* (Jean-Philippe Aumasson)
- *Alice and Bob Learn Application Security* (Tanya Janca): secure development practice
- *Container Security* (Liz Rice)
- OWASP Top 10, ASVS, Cheat Sheet Series, API Security Top 10, and the OWASP LLM Applications Top 10 (for prompt injection and AI-specific risks); NIST SSDF (SP 800-218); CWE Top 25; SLSA framework

**Tie-break rules when sources conflict:** the codebase's existing conventions first, then the simplest design **that meets the measured requirements**, then any book's advice. Simplicity wins until a measurement shows the simple design fails a stated target; at that point the evidence wins, and the larger design goes to the human as a decision (2.1, step 5) rather than being built unasked.
