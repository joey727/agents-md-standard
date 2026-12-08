# 3.7 Live Preview & Walkthrough

<!-- Generated from AGENTS.md v1.0.0 by scripts/build_modular.py. Do not edit by hand.
     Canonical source: AGENTS.md at the repository root. If this file
     conflicts with the canonical standard, the standard wins. -->

#### 3.7 Live Preview & Walkthrough (applies to EVERY kind of change)
The human must be able to **see and try the change running**, not just read a diff. This applies to all changes: UI redesigns, new features, API changes, backend logic, data pipelines, CLI tools, background jobs, migrations, integrations, config, and refactors. Skip it only if the change is truly invisible (e.g. a comment fix), and say so.

**Keep it proportionate.** Scale the preview to the tier (2.0) and the change type. A small API or backend change needs the running app plus a transcript of real requests and responses (success, validation error, auth failure), not screenshots, a browser, or a polished demo. Screenshots, multi-state UI tours, and recordings are for changes that have a UI.

**a) Spin it up**
1. Build and start the real application in the sandbox using the Start preview command recorded in `PROJECT.md` (Section 0). Run it as it would run in practice, not a stub.
2. **Seed realistic demo data** so screens and flows aren't empty: enough variety to show populated, empty, error, and edge states.
3. Wait until it is healthy (health check or successful request) before handing it over.
4. **If the sandbox can expose it, give the human a clickable link** (the sandbox's forwarded or public preview URL, with the port and any needed path or login). Test the link yourself first, from outside the app's own process where possible.
5. If a shareable link is not possible in the environment, say so plainly, then deliver the next best thing: exact run commands for the human to run locally, plus screenshots or a screen recording of the verified flow. **Never claim a link works unless you opened it.**
6. Provide any needed demo credentials (test accounts only, never real secrets) and note that the data is fake.

**b) How to preview each kind of change**
| Change type | What to spin up and show |
|---|---|
| UI / dashboard / design | The running app at the exact page, plus before/after screenshots at desktop and mobile widths; every state: loading, empty, error, populated |
| New feature / flow | The full user journey end-to-end, starting from the entry point a real user would use |
| API / backend | Live API plus interactive docs (Swagger/OpenAPI, or a ready-to-run request collection) and sample requests and responses for success, validation error, and auth failure |
| Data pipeline / job / queue | Run it on sample data; show input, output, logs, and metrics; show a failure and retry |
| CLI / script | Exact commands with real output captured, including `--help` and an error case |
| DB schema / migration | Before/after schema, migrate up and down on seeded data, a query proving data integrity |
| Performance work | The benchmark/load results with a chart or table, plus a flame graph or query plan if relevant |
| Config / infra / refactor | Evidence that behavior is unchanged (same outputs/tests) or intentionally changed, plus a diagram if structure changed |

**c) Drive it yourself first**
Before handing over the link, operate the running app the way a user would (browser automation or scripted requests): click through the flow, submit forms, trigger errors, and check the browser console and server logs for errors or warnings. Fix what you find. The human's first look should not be the first time anyone ran it.

**d) Provide a walkthrough**
Deliver a short, numbered guided tour so the human can verify quickly:
1. **What to open:** link, page, or command, and the login if needed.
2. **Steps to follow:** numbered, concrete actions ("Click *Create new item*, fill the form, press Save").
3. **What they should see:** the expected result at each step.
4. **What changed:** a before/after comparison (screenshots, output, or diff summary).
5. **Edge cases and error states to try**, and how to trigger them.
6. **Known limitations and rough edges:** be candid.
7. **How to stop/reset:** how to shut down the server and reseed the data.

**e) Keep it honest and safe**
- The preview runs on demo data in the sandbox only. Never point a preview at production data or live third-party services. Mock or sandbox them and say so.
- Don't leave processes running or ports exposed after the human is done. Include the teardown step.
- If the preview reveals a problem, fix it or report it, and do not hide it to make the demo look clean.

---
