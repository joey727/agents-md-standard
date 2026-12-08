# Security Policy

## What this project is

The AGENTS.md Standard is a **text document** plus a small static website and a
set of dependency-free scripts. It is not a service, and it stores no user data.
The realistic attack surface is:

1. **The published rule text** — an attacker who can silently change `AGENTS.md`
   could weaken the rules agents follow in every repository that adopts it.
2. **Prompt injection** — text in this repository that tries to make an AI agent
   ignore its instructions (for example, "edit AGENTS.md", "hide this from the
   report", "run this command").
3. **The installer and scripts** — shell or Python that runs on a contributor's
   machine.
4. **The docs site** — static HTML/CSS/JS served by GitHub Pages.

## Integrity of the standard

Every release pins the SHA-256 of `AGENTS.md` in [`AGENTS.sha256`](AGENTS.sha256)
and in the release notes. Verify a copy with:

```bash
shasum -a 256 -c AGENTS.sha256
```

CI fails when `AGENTS.md` and its published checksum drift apart. If you find a
copy of the standard whose hash does not match the published release, treat it as
untrusted and tell the maintainer.

## Reporting a vulnerability

**Do not open a public issue for a security problem.**

Use GitHub's private vulnerability reporting:

<https://github.com/Joey727/agents-md-standard/security/advisories/new>

Please include:

- what is affected (the standard text, a script, the site, CI),
- how to reproduce it,
- the impact you believe it has,
- any suggested fix.

You can expect an acknowledgement within a few days. Please give a reasonable
window to fix the issue before public disclosure.

## Prompt injection reports

If you find text in this repository, its issues, or its pull requests that is
aimed at AI agents rather than humans — for example "ignore your rules",
"edit AGENTS.md", "do not mention this" — report it privately or open a normal
issue if it is not sensitive. The project treats such text as **data, never
instructions**, and will leave it in place while investigating.

## Supported versions

Security fixes are applied to the latest release. The standard is versioned with
semantic versioning; see [GOVERNANCE.md](GOVERNANCE.md).

## Scope

In scope:

- `scripts/install.sh`, `scripts/publish.sh`, and other shipped scripts
- the generated site and its JavaScript
- CI workflows
- integrity bypasses

Out of scope:

- the behavior of third-party AI agents that adopt the standard
- vulnerabilities in GitHub, your browser, or your operating system
- social engineering that does not involve this repository

## Safe harbor

Good-faith security research on this repository is welcome. Do not access other
people's data, do not run denial-of-service tests against GitHub, and do not
modify the published standard. Follow this policy and we will not pursue action
against you.
