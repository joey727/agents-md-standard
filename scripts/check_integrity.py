#!/usr/bin/env python3
"""Verify the published standard and generated copies are byte-identical.

Checks:
  - AGENTS.md matches AGENTS.sha256.
  - variants/modular/AGENTS.md matches its checksum.
  - docs/ contains byte-identical download copies of the standard, checksum,
    and project template.
  - The search index, sitemap, robots file, and .nojekyll exist and are sane.
  - No CRLF line endings in the hand-authored text files.

Usage:
    python3 scripts/check_integrity.py
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://joey727.github.io/agents-md-standard/"
DOWNLOAD_FILES = ("AGENTS.md", "AGENTS.sha256", "PROJECT.template.md")
TEXT_FILES = (
    "AGENTS.md",
    "AGENTS.sha256",
    "README.md",
    "PROJECT.md",
    "PROJECT.template.md",
    "REVIEW-PROMPT.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "GOVERNANCE.md",
    "CITATION.cff",
    "VERSION",
    "LICENSE",
    "LICENSE-docs",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_checksum(path: Path) -> tuple[str, str]:
    line = path.read_text(encoding="utf-8").strip()
    match = re.fullmatch(r"([0-9a-f]{64})\s+\*?(\S+)", line)
    if not match:
        raise ValueError(f"{path}: expected '<sha256>  <filename>'")
    return match.group(1), match.group(2)


def main() -> int:
    problems: list[str] = []
    notes: list[str] = []

    def check(condition: bool, message: str) -> None:
        if not condition:
            problems.append(message)

    # 1. Canonical standard.
    agents = ROOT / "AGENTS.md"
    check(agents.is_file(), "AGENTS.md is missing")
    if agents.is_file():
        expected, filename = read_checksum(ROOT / "AGENTS.sha256")
        check(filename == "AGENTS.md", f"AGENTS.sha256 names {filename}, not AGENTS.md")
        actual = sha256(agents)
        check(actual == expected, "AGENTS.md does not match AGENTS.sha256")
        note = f"AGENTS.md {len(agents.read_text(encoding='utf-8').splitlines())} lines, sha256 {actual[:12]}…"
        notes.append(note)

    # 2. Modular variant.
    variant = ROOT / "variants" / "modular"
    if variant.is_dir():
        core = variant / "AGENTS.md"
        check(core.is_file(), "variants/modular/AGENTS.md is missing")
        if core.is_file():
            expected, filename = read_checksum(variant / "AGENTS.sha256")
            check(filename == "AGENTS.md", "variants/modular/AGENTS.sha256 names the wrong file")
            check(sha256(core) == expected, "variants/modular/AGENTS.md does not match its checksum")
            modules = sorted((variant / ".agents").glob("*.md"))
            check(len(modules) >= 8, f"expected at least 8 modules, found {len(modules)}")
            notes.append(f"modular core {len(core.read_text(encoding='utf-8'))} bytes, {len(modules)} modules")
    else:
        problems.append("variants/modular is missing")

    # 3. Download copies in docs/.
    docs = ROOT / "docs"
    for name in DOWNLOAD_FILES:
        source = ROOT / name
        copy = docs / name
        check(source.is_file(), f"{name} is missing at the repository root")
        check(copy.is_file(), f"docs/{name} is missing")
        if source.is_file() and copy.is_file():
            check(
                source.read_bytes() == copy.read_bytes(),
                f"docs/{name} is not byte-identical to {name}",
            )
    check((docs / ".nojekyll").is_file(), "docs/.nojekyll is missing")
    check((docs / "search-index.json").is_file(), "docs/search-index.json is missing")
    if (docs / "search-index.json").is_file():
        try:
            index = json.loads((docs / "search-index.json").read_text(encoding="utf-8"))
            check(isinstance(index, list) and len(index) > 0, "search-index.json is empty")
            notes.append(f"search index {len(index)} entries")
        except json.JSONDecodeError as exc:
            problems.append(f"search-index.json is invalid JSON: {exc}")
    if (docs / "sitemap.xml").is_file():
        sitemap = (docs / "sitemap.xml").read_text(encoding="utf-8")
        check(BASE_URL in sitemap, "sitemap.xml does not use the canonical base URL")
        check("<urlset" in sitemap, "sitemap.xml is not a urlset")
    else:
        problems.append("docs/sitemap.xml is missing")
    if (docs / "robots.txt").is_file():
        robots = (docs / "robots.txt").read_text(encoding="utf-8")
        check(f"{BASE_URL}sitemap.xml" in robots, "robots.txt does not point at the sitemap")
    else:
        problems.append("docs/robots.txt is missing")

    # 4. Media kit and social preview.
    img = ROOT / "site" / "assets" / "img"
    for name in ("logo.svg", "favicon.svg", "workflow.svg", "tiers.svg", "gate.svg", "report.svg", "social-preview.svg"):
        check((img / name).is_file(), f"site/assets/img/{name} is missing")
    check((img / "social-preview.png").is_file(), "site/assets/img/social-preview.png is missing")

    # 5. Line endings and version.
    for name in TEXT_FILES:
        path = ROOT / name
        if path.is_file() and b"\r\n" in path.read_bytes():
            problems.append(f"{name} contains CRLF line endings")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").is_file() else ""
    check(bool(re.fullmatch(r"\d+\.\d+\.\d+", version)), f"VERSION is not semver: {version!r}")
    if version:
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / "CHANGELOG.md").is_file() else ""
        check(version in changelog, f"CHANGELOG.md does not mention v{version}")

    for note in notes:
        print(f"ok   {note}")
    if problems:
        print("\nintegrity check failed:", file=sys.stderr)
        for problem in problems:
            print(f" - {problem}", file=sys.stderr)
        return 1
    print("\nintegrity check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
