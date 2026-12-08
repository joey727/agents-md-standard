#!/usr/bin/env python3
"""Dependency-free Markdown checks for the project's own documentation.

This is not a full Markdown linter. It checks the things that break this repo:
a document without a title, unbalanced fences, CRLF, a missing final newline,
and relative links that do not resolve. The canonical AGENTS.md is checked by
the site and integrity checks, not here.

Usage:
    python3 scripts/check_markdown.py [FILE ...]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = [
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "GOVERNANCE.md",
    "CHANGELOG.md",
    "PROJECT.md",
    "PROJECT.template.md",
    "REVIEW-PROMPT.md",
    "examples/README.md",
    "examples/web-app/PROJECT.md",
    "examples/api/PROJECT.md",
    "examples/monorepo/PROJECT.md",
    "examples/cli/PROJECT.md",
    "variants/modular.README.md",
]

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s*```")


def check_file(path: Path) -> list[str]:
    problems: list[str] = []
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    data = path.read_bytes()
    if b"\r\n" in data:
        problems.append(f"{rel}: CRLF line endings")
    if not data.endswith(b"\n"):
        problems.append(f"{rel}: no final newline")
    text = data.decode("utf-8")
    lines = text.splitlines()
    first_heading = next((line for line in lines if re.match(r"^#{1,6}\s", line)), None)
    if first_heading is None or not first_heading.startswith("# "):
        problems.append(f"{rel}: first heading is not a level-1 heading")
    if sum(1 for line in lines if FENCE_RE.match(line)) % 2:
        problems.append(f"{rel}: unbalanced code fence")
    for number, line in enumerate(lines, 1):
        for target in LINK_RE.findall(line):
            if target.startswith(("http://", "https://", "mailto:", "#", "/")):
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            resolved = (path.parent / clean).resolve()
            if not resolved.exists():
                problems.append(f"{rel}:{number}: broken relative link: {target}")
    return problems


def main() -> int:
    args = sys.argv[1:]
    if args:
        paths = [Path(arg) for arg in args]
    else:
        paths = [ROOT / name for name in DEFAULT]
    problems: list[str] = []
    for path in paths:
        if not path.is_file():
            problems.append(f"missing Markdown file: {path}")
            continue
        problems.extend(check_file(path))
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"\n{len(problems)} Markdown problem(s)", file=sys.stderr)
        return 1
    print(f"checked {len(paths)} Markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
