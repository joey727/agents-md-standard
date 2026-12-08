<div align="center">

# AGENTS.md Standard

**A workflow and verification standard for AI coding agents.**

Stop accepting "it should work." Make the agent plan in the open, prove the
change runs, and say what it could not verify.

[**Documentation**](https://joey727.github.io/agents-md-standard/) ·
[The standard](AGENTS.md) ·
[Report format](https://joey727.github.io/agents-md-standard/report.html) ·
[Security](SECURITY.md)

</div>

---

## Install

Copy the standard and the project template into the root of your repository:

```bash
git clone --depth 1 https://github.com/Joey727/agents-md-standard /tmp/agents-md
sh /tmp/agents-md/scripts/install.sh /path/to/your/repo
```

The installer verifies the SHA-256 of `AGENTS.md` before copying and refuses to
overwrite an existing standard. Manual install is just `cp AGENTS.md
PROJECT.template.md /path/to/your/repo/`.

> The standard tells agents never to `curl | sh`. Do the same here: clone the
> repository, read the script, then run it.

## What it changes

- **A tiered process.** A typo stays small; auth, payments, migrations, and hot
  paths get the full treatment.
- **A mandatory verification gate.** Lint, types, tests, build, real behavioral
  checks, and security checks, run or explicitly reported rather than assumed.
- **A live preview for every change.** The agent drives the running app and
  hands you a walkthrough, not a promise.
- **A required report.** What changed, what was verified, what was skipped, and
  what needs your decision. No silent omissions.

Works with any agent that reads `AGENTS.md`: Codex, opencode, Cursor, Gemini CLI,
Aider, Zed, and others. For tools that use a different filename, see the
[adoption guide](https://joey727.github.io/agents-md-standard/adoption.html).

## Integrity

```bash
shasum -a 256 -c AGENTS.sha256
```

If the hash does not match a published release, treat the copy as untrusted.

## Contributing

The standard is human-owned. Agents propose rule changes; they never edit
`AGENTS.md`. See [GOVERNANCE.md](GOVERNANCE.md) and
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code and scripts: [MIT](LICENSE). Prose and documentation:
[CC BY 4.0](LICENSE-docs). Attribution: *AGENTS.md Standard* by Joshua Sackey
(Joey727).
