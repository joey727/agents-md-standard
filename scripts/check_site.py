#!/usr/bin/env python3
"""Validate the generated site: links, anchors, required metadata, structure.

Run after `make build`. Exits non-zero on any error. No network access.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

LINK_RE = re.compile(r'(?:href|src)="([^"]+)"')
ID_RE = re.compile(r'\bid="([^"]+)"')
IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
SVG_RE = re.compile(r"<svg\b[^>]*>", re.I)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
DESC_RE = re.compile(r'<meta name="description" content="([^"]*)"', re.I)
CANON_RE = re.compile(r'<link rel="canonical" href="([^"]*)"', re.I)


class TagBalance(HTMLParser):
    VOID = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }
    OPTIONAL = {"li", "p", "tr", "td", "th", "thead", "tbody", "option", "dt", "dd"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, tuple[int, int]]] = []
        self.problems: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self.VOID:
            return
        self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag: str, attrs) -> None:
        return

    def handle_endtag(self, tag: str) -> None:
        if tag in self.VOID:
            return
        if not self.stack:
            self.problems.append(f"stray </{tag}> at {self.getpos()}")
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        index = next(
            (i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag),
            None,
        )
        if index is None:
            self.problems.append(f"stray </{tag}> at {self.getpos()}")
            return
        between = [t for t, _ in self.stack[index + 1 :]]
        if all(t in self.OPTIONAL for t in between):
            del self.stack[index:]
        else:
            top, pos = self.stack[-1]
            self.problems.append(
                f"</{tag}> at {self.getpos()} closes across <{top}> opened at {pos}"
            )
            del self.stack[index:]

    def finish(self) -> list[str]:
        for tag, pos in self.stack:
            if tag not in self.OPTIONAL:
                self.problems.append(f"unclosed <{tag}> opened at {pos}")
        return self.problems


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not DOCS.is_dir():
        print("docs/ does not exist; run make build", file=sys.stderr)
        return 1

    pages = sorted(DOCS.glob("*.html"))
    if not pages:
        print("no HTML pages in docs/", file=sys.stderr)
        return 1

    ids: dict[str, set[str]] = {}
    for page in pages:
        text = page.read_text(encoding="utf-8")
        ids[page.name] = set(ID_RE.findall(text))

        if "{{" in text:
            errors.append(f"{page.name}: unexpanded template placeholder")
        if not TITLE_RE.search(text):
            errors.append(f"{page.name}: missing <title>")
        if not DESC_RE.search(text) or not DESC_RE.search(text).group(1).strip():
            errors.append(f"{page.name}: missing or empty meta description")
        if not CANON_RE.search(text):
            errors.append(f"{page.name}: missing canonical link")
        if len(re.findall(r"<h1\b", text, re.I)) != 1:
            errors.append(f"{page.name}: expected exactly one <h1>")
        if '<main id="main"' not in text:
            errors.append(f"{page.name}: missing <main id=\"main\">")
        if 'lang="en"' not in text[:200]:
            errors.append(f"{page.name}: missing lang=\"en\"")

        duplicates = sorted({i for i in ids[page.name] if text.count(f'id="{i}"') > 1})
        if duplicates:
            errors.append(f"{page.name}: duplicate ids: {', '.join(duplicates)}")

        for img in IMG_RE.findall(text):
            if "alt=" not in img:
                errors.append(f"{page.name}: <img> without alt: {img[:80]}")

        for svg in SVG_RE.findall(text):
            if "aria-hidden" not in svg and "role=" not in svg:
                warnings.append(f"{page.name}: inline <svg> without aria-hidden/role: {svg[:80]}")

        checker = TagBalance()
        checker.feed(text)
        for problem in checker.finish():
            errors.append(f"{page.name}: {problem}")

        for raw in LINK_RE.findall(text):
            if raw.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            parts = urlsplit(raw)
            if parts.scheme in ("http", "https"):
                continue
            path = unquote(parts.path)
            if path.startswith("/agents-md-standard/"):
                target = DOCS / path[len("/agents-md-standard/") :]
            elif path.startswith("/"):
                errors.append(f"{page.name}: root-absolute link outside the site base: {raw!r}")
                continue
            else:
                target = page if not path else (page.parent / path).resolve()
            if not target.is_file():
                errors.append(f"{page.name}: broken link {raw!r}")
                continue
            if parts.fragment and target.suffix == ".html":
                target_ids = ids.get(target.name)
                if target_ids is None:
                    target_ids = set(ID_RE.findall(target.read_text(encoding="utf-8")))
                if unquote(parts.fragment) not in target_ids:
                    errors.append(
                        f"{page.name}: missing anchor #{parts.fragment} in {target.name}"
                    )

    # sitemap
    sitemap = DOCS / "sitemap.xml"
    if not sitemap.is_file():
        errors.append("missing sitemap.xml")
    else:
        sitemap_text = sitemap.read_text(encoding="utf-8")
        locs = re.findall(r"<loc>([^<]+)</loc>", sitemap_text)
        expected = {
            "https://joey727.github.io/agents-md-standard/"
            + ("" if p.name == "index.html" else p.name)
            for p in pages
            if p.name != "404.html"
        }
        missing = expected - set(locs)
        extra = set(locs) - expected
        if missing:
            errors.append(f"sitemap missing: {', '.join(sorted(missing))}")
        if extra:
            errors.append(f"sitemap has unknown urls: {', '.join(sorted(extra))}")

    robots = DOCS / "robots.txt"
    if not robots.is_file() or "sitemap.xml" not in robots.read_text(encoding="utf-8"):
        errors.append("robots.txt missing or has no Sitemap line")

    # search index
    search = DOCS / "search-index.json"
    if not search.is_file():
        errors.append("missing search-index.json")
    else:
        try:
            entries = json.loads(search.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            entries = []
            errors.append(f"search-index.json is not valid JSON: {exc}")
        if not isinstance(entries, list) or not entries:
            errors.append("search-index.json is empty or not a list")
        for entry in entries if isinstance(entries, list) else []:
            if not entry.get("t") or not entry.get("u"):
                errors.append(f"search entry missing title/url: {entry}")
                continue
            parts = urlsplit(entry["u"])
            target = DOCS / parts.path
            if not target.is_file():
                errors.append(f"search entry points to missing page: {entry['u']}")
                continue
            if parts.fragment:
                target_ids = ids.get(target.name) or set(
                    ID_RE.findall(target.read_text(encoding="utf-8"))
                )
                if unquote(parts.fragment) not in target_ids:
                    errors.append(f"search entry has missing anchor: {entry['u']}")

    # downloadable copies must be byte-identical
    for name in ("AGENTS.md", "AGENTS.sha256", "PROJECT.template.md"):
        copy_path = DOCS / name
        root_path = ROOT / name
        if not copy_path.is_file():
            errors.append(f"missing downloadable copy: docs/{name}")
        elif sha256(copy_path) != sha256(root_path):
            errors.append(f"docs/{name} differs from {name}")

    # integrity
    checksum_file = ROOT / "AGENTS.sha256"
    if checksum_file.is_file():
        expected_hash = checksum_file.read_text(encoding="utf-8").split()[0]
        actual = sha256(ROOT / "AGENTS.md")
        if expected_hash != actual:
            errors.append("AGENTS.sha256 does not match AGENTS.md")

    print(f"checked {len(pages)} pages")
    for warning in warnings:
        print(f"warning: {warning}")
    if errors:
        print(f"\n{len(errors)} error(s):", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print("site checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
