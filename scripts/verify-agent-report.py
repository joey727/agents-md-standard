#!/usr/bin/env python3
"""Check an agent's end-of-task report against Section 7 of AGENTS.md.

This is a lint, not a judge. It checks that the machine-checkable parts are
present: required headings, at least one executed verification, a reason for
every unchecked item, and no leftover template placeholders. It cannot tell
whether the claims are true.

Usage:
    python3 scripts/verify-agent-report.py report.md
    python3 scripts/verify-agent-report.py report.md --tier 2
    python3 scripts/verify-agent-report.py - --tier 1 --strict
    cat report.md | python3 scripts/verify-agent-report.py -

Exit codes:
    0  the report has the required structure
    1  one or more structural problems
    2  usage error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BASE_SECTIONS = [
    "Summary",
    "Changes",
    "Verification",
    "Suggested changes to AGENTS.md",
    "Needs Your Decision",
]

TIER_SECTIONS = {
    1: [],
    2: [
        "Live Preview & Walkthrough",
        "Performance & Load",
        "Risks & Notes",
        "Security Notes",
        "Project file",
    ],
    3: [
        "Live Preview & Walkthrough",
        "Performance & Load",
        "Risks & Notes",
        "Security Notes",
        "Project file",
    ],
}

PLACEHOLDERS = [
    re.compile(r"<preview URL>", re.I),
    re.compile(r"<test account>", re.I),
    re.compile(r"<anything NOT run>", re.I),
    re.compile(r"<what you ran", re.I),
    re.compile(r"<why>", re.I),
    re.compile(r"<how>", re.I),
    re.compile(r"<list>", re.I),
    re.compile(r"<rule/section", re.I),
    re.compile(r"<n fixed", re.I),
    re.compile(r"\bTODO\b"),
    re.compile(r"\bTBD\b"),
    re.compile(r"\bFIXME\b"),
]

SECRET_PATTERNS = [
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "GitHub token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "GitHub fine-grained token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "API secret key"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bpostgres(?:ql)?://[^:\s]+:[^@\s]+@"), "database URL with password"),
]


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def strip_fences(text: str) -> str:
    lines = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = None
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            if current:
                sections[current].append(line)
            continue
        if not in_fence:
            match = re.match(r"^##\s+(.+?)\s*$", line)
            if match:
                current = normalize(match.group(1))
                sections.setdefault(current, [])
                continue
        if current:
            sections[current].append(line)
    return {key: "\n".join(value).strip() for key, value in sections.items()}


def find_section(sections: dict[str, str], wanted: str) -> str | None:
    key = normalize(wanted)
    if key in sections:
        return sections[key]
    # Accept a shorter or longer heading only at a word boundary. Do not let
    # "Changes" match "Suggested changes to AGENTS.md".
    for existing, body in sections.items():
        if existing.startswith(key + " ") or key.startswith(existing + " "):
            return body
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", help="path to the report markdown, or - for stdin")
    parser.add_argument("--tier", type=int, choices=(1, 2, 3), help="expected tier")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--json", action="store_true", help="print a JSON summary")
    args = parser.parse_args()

    if args.report == "-":
        text = sys.stdin.read()
        label = "<stdin>"
    else:
        path = Path(args.report)
        if not path.is_file():
            print(f"error: no such file: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        label = str(path)

    errors: list[str] = []
    warnings: list[str] = []
    sections = split_sections(text)

    declared_tier = None
    tier_match = re.search(r"^\s*[-*]?\s*Tier\s*:\s*([123])\b", text, re.I | re.M)
    if tier_match:
        declared_tier = int(tier_match.group(1))
    tier = args.tier or declared_tier
    if tier is None:
        warnings.append("no tier found; pass --tier to check tier-specific sections")
    elif args.tier and declared_tier and args.tier != declared_tier:
        errors.append(f"report declares Tier {declared_tier}, but --tier {args.tier} was given")

    required = list(BASE_SECTIONS)
    if tier:
        required.extend(TIER_SECTIONS[tier])
    for name in required:
        body = find_section(sections, name)
        if body is None:
            errors.append(f"missing section: ## {name}")
        elif not body.strip():
            errors.append(f"empty section: ## {name}")

    verification = find_section(sections, "Verification")
    if verification is not None:
        checked = re.findall(r"^\s*[-*]\s*\[[xX]\]", verification, re.M)
        unchecked = re.findall(r"^\s*[-*]\s*\[\s\]\s*(.*)$", verification, re.M)
        if not checked:
            errors.append("## Verification contains no checked item (- [x])")
        for item in unchecked:
            reason = re.split(r"\s+[—–-]\s+|:\s+|\s+\(because\s+", item, maxsplit=1)
            if len(reason) < 2 or not reason[1].strip() or reason[1].strip().lower() in {"why", "reason"}:
                errors.append(f"unchecked verification item has no reason: {item.strip()[:80]}")

    visible = strip_fences(text)
    for pattern in PLACEHOLDERS:
        for match in pattern.finditer(visible):
            line = visible[: match.start()].count("\n") + 1
            errors.append(f"leftover template placeholder on line {line}: {match.group(0)}")

    for pattern, name in SECRET_PATTERNS:
        if pattern.search(visible):
            message = f"possible {name} in the report; redact it"
            if args.strict:
                errors.append(message)
            else:
                warnings.append(message)

    if len(text.splitlines()) < 8:
        warnings.append("report is very short; make sure every gap is explicit")

    summary = {
        "report": label,
        "tier": tier,
        "sections": len(sections),
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"checked {label}: {len(sections)} sections, tier {tier or 'unknown'}")
        for warning in warnings:
            print(f"warn  {warning}")
        for error in errors:
            print(f"error {error}")
        if errors:
            print(f"\n{len(errors)} problem(s)")
        else:
            print("\nreport structure passed")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
