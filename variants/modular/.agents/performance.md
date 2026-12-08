# 3.5 Performance, Load & Scalability

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

#### 3.5 Performance, Load & Scalability
Every change must be assessed for its effect on load and performance. For high-throughput, data-processing, queue, streaming, or latency-sensitive systems, this is a **hard gate**, not a spot-check.

**a) Before coding, state the performance envelope**
- Expected load: requests/sec, messages/sec, rows per job, payload sizes, concurrent users, growth over 12 months.
- Targets: p50/p95/p99 latency, throughput, memory ceiling, error rate. If the user hasn't given targets, propose them and ask.
- Identify the **hot path** and the **bottleneck resource** (CPU, memory, disk I/O, network, DB connections, locks, downstream rate limits).

**b) Reason about it first (analysis)**
- State the time and space complexity of the new code in terms of the real input size. Flag anything worse than O(n log n) on unbounded input.
- Check for: N+1 queries, missing indexes, full table scans, unbounded loops/lists/result sets, missing pagination, chatty network calls, synchronous work that should be async/batched, large objects loaded into memory, lock contention, hot keys, thundering herd, cache stampede.
- Prefer streaming and batching over loading everything into memory. Prefer bounded queues and bounded concurrency over unbounded fan-out.

**c) Resilience under load (design checklist)**
- **Backpressure:** what happens when producers outpace consumers? Queues must be bounded with a defined overflow policy (block, drop, shed, dead-letter).
- **Timeouts** on every external call; **retries** bounded, with exponential backoff and jitter; **circuit breakers** around flaky dependencies.
- **Idempotency:** safe to process the same message or request twice.
- **Graceful degradation:** define what is dropped or slowed first under overload.
- **Concurrency safety:** no shared mutable state without protection; check for race conditions, deadlocks, and lost updates.
- **Resource limits:** connection pools sized deliberately; file handles, threads, and memory capped.

**d) Measure (required evidence)**
- Run the **benchmark** for changed hot-path functions and the **load test** for changed endpoints or pipelines, using realistic data volumes and shapes, not toy data.
- Capture a **baseline on the unchanged code first**, then the numbers after the change. Report both in the same units, same environment, same dataset.
- Use a profiler (CPU/heap/flame graph) and database `EXPLAIN` / query plans to find the real bottleneck before optimizing. Never optimize on a hunch.
- Test at **1x and 10x** expected load, and 100x where the environment allows, to find where it bends or breaks, and note the breaking point. List any level or soak run you couldn't do (e.g. a 2-core sandbox where the load generator competes with the server for CPU) as NOT RUN, with the reason.
- Always test the **worst-case input** for the new code, not only the typical one: no-match searches, full scans, maximum page sizes, largest payloads, hottest keys.
- Check for **regressions** in memory growth and leaks during a sustained (soak) run.
- Beware sandbox noise: results from a shared sandbox are relative, not absolute. Say so, and compare before vs after in the same environment.

**e) Optimize responsibly**
- Make it correct, then clear, then measure, then fast, in that order. Do not trade readability for speed unless a measurement shows the need and a comment records the reason and the numbers.
- Optimize algorithms and data structures before micro-optimizations. Reduce work (index, cache, batch, precompute) before adding hardware or threads.
- Any cache needs a defined invalidation strategy, a size bound, and a plan for stampedes.

**f) Observability for the new code**
- Add metrics (rate, errors, latency histograms, queue depth, saturation), structured logs with correlation IDs, and tracing where relevant, so performance problems are visible in production.
- For anything that processes data at volume, propose an alert or SLO threshold.

**g) Report**
Include a before/after table: throughput, p50/p95/p99 latency, CPU, memory, DB query count/time. State the load profile used and any limits found.

**h) If the target is missed**
Report the gap honestly with numbers. Then apply the unattended rule (2.1, step 5): ship the safe improvement, and bring the bigger design options (index, cache, queue, new datastore, rate limiting) to the human as a decision. A missed target is a finding to report, not something to hide or to "fix" by quietly rewriting the architecture.
