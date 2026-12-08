#!/usr/bin/env python3
"""A small, dependency-free secret-pattern scan for the repository.

This is a guardrail, not a replacement for gitleaks or a dedicated secret
scanner. It looks for common credential shapes in text files and exits non-zero
when it finds one. It deliberately skips binaries, the build output directory,
and VCS metadata.

Usage:
    python3 scripts/check_secrets.py [PATH ...]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "dist", "__pycache__", "node_modules", ".venv", "venv"}
SKIP_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".webm", ".mov",
}

PATTERNS = [
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key ID"),
    (re.compile(r"\bASIA[0-9A-Z]{16}\b"), "AWS temporary access key ID"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "GitHub personal access token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "GitHub fine-grained token"),
    (re.compile(r"\bgho_[A-Za-z0-9]{36}\b"), "GitHub OAuth token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "OpenAI-style secret key"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "Slack token"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"), "Google API key"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bpostgres(?:ql)?://[^:\s/]+:[^@\s/]+@"), "database URL with a password"),
    (re.compile(r"\bmongodb(?:\+srv)?://[^:\s/]+:[^@\s/]+@"), "MongoDB URL with a password"),
    (re.compile(r"\bredis://[^:\s/]*:[^@\s/]+@"), "Redis URL with a password"),
]


def iter_files(paths: list[Path]):
    for base in paths:
        if base.is_file():
            yield base
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.suffix.lower() in SKIP_SUFFIXES:
                continue
            yield path


def main() -> int:
    args = [Path(arg) for arg in sys.argv[1:]]
    paths = args or [ROOT]
    findings: list[tuple[Path, int, str]] = []
    scanned = 0
    for path in iter_files(paths):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        for number, line in enumerate(text.splitlines(), 1):
            for pattern, label in PATTERNS:
                if pattern.search(line):
                    findings.append((path, number, label))
    for path, number, label in findings:
        rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        print(f"{rel}:{number}: possible {label}")
    print(f"scanned {scanned} text files; {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
