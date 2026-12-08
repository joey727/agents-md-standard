#!/usr/bin/env python3
"""Build the static AGENTS.md Standard site into docs/.

No third-party packages. Deterministic: running twice produces identical bytes.
Use --check to verify that docs/ matches the source (CI does this).
"""

from __future__ import annotations

import argparse
import filecmp
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import md_to_html  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DOCS = ROOT / "docs"
PAGES_JSON = SITE / "pages.json"
LAYOUT = SITE / "layout.html"
BASE_URL = "https://joey727.github.io/agents-md-standard/"
SITE_NAME = "AGENTS.md Standard"
AUTHOR = {"@type": "Person", "name": "Joshua Sackey", "url": "https://github.com/Joey727"}

INCLUDE_RE = re.compile(r"^\s*\{\{include:([^}]+)\}\}\s*$", re.M)
TAG_RE = re.compile(r"<[^>]+>")
HEADING_RE = re.compile(r'<h([23])\s+id="([^"]+)"[^>]*>(.*?)</h\1>', re.S)
WS_RE = re.compile(r"\s+")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def plain(fragment: str) -> str:
    text = re.sub(r"<(svg|script|style)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    text = TAG_RE.sub(" ", text)
    return WS_RE.sub(" ", html.unescape(text)).strip()


def expand_includes(text: str) -> str:
    def repl(m: re.Match) -> str:
        rel = m.group(1).strip()
        target = (SITE / rel).resolve()
        if SITE.resolve() not in target.parents and target != SITE.resolve():
            raise SystemExit(f"include escapes site/: {rel}")
        if not target.is_file():
            raise SystemExit(f"missing include: {rel}")
        return read_text(target)

    return INCLUDE_RE.sub(repl, text)


def render_nav(pages: list[dict], current: str | None = None, base: str = "") -> str:
    links = []
    for p in pages:
        if not p.get("top"):
            continue
        links.append(
            f'<a class="nav-link" href="{base}{p["slug"]}.html"{active(p, current)}>'
            f'{html.escape(p["nav"])}</a>'
        )
    return "\n".join(links)


def active(page: dict, current: str | None = None) -> str:
    return ' aria-current="page"' if page["slug"] == current else ""


def render_sidebar(pages: list[dict], current: str) -> str:
    sections: dict[str, list[dict]] = {}
    for p in pages:
        if p.get("sidebar") is False or p["slug"] in ("index", "404"):
            continue
        sections.setdefault(p.get("section", "Docs"), []).append(p)

    out = ['<nav class="sidebar-nav" aria-label="Documentation">']
    for section, items in sections.items():
        out.append(f'<p class="sidebar-title">{html.escape(section)}</p><ul>')
        for p in items:
            cls = ' class="current"' if p["slug"] == current else ""
            out.append(
                f'<li{cls}><a href="{p["slug"]}.html">{html.escape(p["nav"])}</a></li>'
            )
        out.append("</ul>")
    out.append("</nav>")
    return "\n".join(out)


def render_pager(pages: list[dict], current: str) -> str:
    order = [
        p for p in pages
        if p.get("sidebar") is not False and p["slug"] not in ("index", "404")
    ]
    idx = next((i for i, p in enumerate(order) if p["slug"] == current), None)
    if idx is None:
        return ""
    parts = ['<nav class="pager" aria-label="Pagination">']
    if idx > 0:
        prev = order[idx - 1]
        parts.append(
            f'<a class="pager-prev" href="{prev["slug"]}.html">'
            f'<span>Previous</span>{html.escape(prev["nav"])}</a>'
        )
    else:
        parts.append('<span class="pager-spacer"></span>')
    if idx + 1 < len(order):
        nxt = order[idx + 1]
        parts.append(
            f'<a class="pager-next" href="{nxt["slug"]}.html">'
            f'<span>Next</span>{html.escape(nxt["nav"])}</a>'
        )
    parts.append("</nav>")
    return "".join(parts)


def render_shell(page: dict, page_head: str, content: str, toc: str, sidebar: str, pager: str) -> str:
    slug = page["slug"]
    if page.get("layout") == "home":
        return f'<main id="main" class="home-main">{content}</main>'
    if page.get("layout") == "bare":
        return f'<main id="main" class="bare-main">{page_head}{content}</main>'
    shell_class = "shell" if toc else "shell no-toc"
    toc_html = f'<aside class="toc-col">{toc}</aside>' if toc else ""
    return (
        f'<div class="{shell_class}">'
        f'<aside class="sidebar" id="sidebar">{sidebar}</aside>'
        f'<main id="main" class="content">{page_head}'
        f'<div class="prose-flow">{content}</div>{pager}</main>'
        f'{toc_html}'
        "</div>"
    )


def heading_label(fragment: str) -> str:
    return plain(re.sub(r'<a class="anchor".*?</a>', "", fragment, flags=re.S))


def render_toc(content: str) -> str:
    matches = HEADING_RE.findall(content)
    if not matches:
        return ""
    nodes: list[dict] = []
    stack: list[tuple[int, list[dict]]] = [(-1, nodes)]
    for lvl, hid, label in matches:
        lvl = int(lvl)
        node = {"id": hid, "text": heading_label(label), "children": []}
        while stack[-1][0] >= lvl:
            stack.pop()
        stack[-1][1].append(node)
        stack.append((lvl, node["children"]))

    def render(items: list[dict]) -> str:
        parts = ["<ul>"]
        for item in items:
            parts.append(f'<li><a href="#{item["id"]}">{html.escape(item["text"])}</a>')
            if item["children"]:
                parts.append(render(item["children"]))
            parts.append("</li>")
        parts.append("</ul>")
        return "".join(parts)

    return (
        '<nav class="toc" aria-label="On this page">'
        '<p class="toc-title">On this page</p>'
        + render(nodes)
        + "</nav>"
    )


def jsonld(page: dict, canonical: str) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "TechArticle" if page["slug"] != "index" else "WebSite",
        "headline": page["title"] if page["slug"] != "index" else SITE_NAME,
        "name": page["title"],
        "description": page["description"],
        "url": canonical,
        "inLanguage": "en",
        "author": AUTHOR,
        "publisher": AUTHOR,
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": BASE_URL},
    }
    return (
        '<script type="application/ld+json">'
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + "</script>"
    )


def snippet(text: str, limit: int = 220) -> str:
    text = re.sub(r"\s+([.,;:!?])", r"\1", plain(text))
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,.;:")
    return cut + "…"


def search_entries(page: dict, content: str) -> list[dict]:
    entries = [
        {
            "t": page["title"],
            "u": page["slug"] + ".html",
            "d": page["description"],
            "s": page.get("section", "Docs"),
        }
    ]
    matches = list(HEADING_RE.finditer(content))
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        body = snippet(content[start:end])
        entries.append(
            {
                "t": heading_label(m.group(3)),
                "u": f'{page["slug"]}.html#{m.group(2)}',
                "d": body,
                "s": page["nav"],
            }
        )
    return entries


def build(dest: Path) -> None:
    pages: list[dict] = json.loads(read_text(PAGES_JSON))
    slugs = [p["slug"] for p in pages]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("duplicate slug in pages.json")

    layout = read_text(LAYOUT)
    version = read_text(ROOT / "VERSION").strip()
    sha = read_text(ROOT / "AGENTS.sha256").split()[0][:12]
    all_entries: list[dict] = []

    dest.mkdir(parents=True, exist_ok=True)

    for page in pages:
        slug = page["slug"]
        if page.get("generated") == "standard":
            md = read_text(ROOT / "AGENTS.md")
            body = md_to_html(md)
            # The page header already provides the h1.
            body = re.sub(r"<h1\b[^>]*>.*?</h1>\s*", "", body, count=1, flags=re.S)
            content = (
                '<article class="prose standard">'
                '<div class="download-bar">'
                '<span>Canonical text, rendered from <code>AGENTS.md</code>.</span>'
                '<a class="btn btn-small" href="AGENTS.md" download>Download .md</a>'
                '<a class="btn btn-small btn-ghost" href="AGENTS.sha256">Checksum</a>'
                "</div>"
                + body
                + "</article>"
            )
        else:
            source = SITE / "pages" / f"{slug}.html"
            if not source.is_file():
                raise SystemExit(f"missing page source: {source}")
            content = expand_includes(read_text(source))

        is_home = page.get("layout") == "home"
        is_bare = page.get("layout") == "bare"
        page_head = ""
        if not is_home and not is_bare:
            page_head = (
                '<header class="page-head">'
                f'<p class="eyebrow">{html.escape(page.get("section", ""))}</p>'
                f'<h1>{html.escape(page["title"])}</h1>'
                f'<p class="lede">{page["description"]}</p>'
                "</header>"
            )

        base = "/agents-md-standard/" if slug == "404" else ""
        canonical = BASE_URL + ("" if slug == "index" else f"{slug}.html")
        meta_title = page["title"] if slug == "index" else f'{page["title"]} · {SITE_NAME}'
        toc = "" if is_home or is_bare else render_toc(content)
        nav = render_nav(pages, slug, base)
        sidebar = "" if is_home or is_bare else render_sidebar(pages, slug)
        pager = "" if is_home or is_bare else render_pager(pages, slug)
        content_shell = render_shell(page, page_head, content, toc, sidebar, pager)

        rendered = layout
        replacements = {
            "{{meta_title}}": html.escape(meta_title),
            "{{title}}": html.escape(page["title"]),
            "{{description}}": html.escape(page["description"], quote=True),
            "{{canonical}}": canonical,
            "{{base}}": base,
            "{{nav}}": nav,
            "{{sidebar}}": sidebar,
            "{{toc}}": toc,
            "{{pager}}": pager,
            "{{content_shell}}": content_shell,
            "{{content}}": content,
            "{{page_head}}": page_head,
            "{{jsonld}}": jsonld(page, canonical),
            "{{version}}": html.escape(version),
            "{{agents_sha}}": html.escape(sha),
            "{{year}}": "2026",
            "{{layout_class}}": f"layout-{page.get('layout', 'doc')}",
            "{{slug}}": slug,
        }
        for key, value in replacements.items():
            rendered = rendered.replace(key, value)
        # Page content is inserted late, so resolve {{base}} again after insertion.
        rendered = rendered.replace("{{base}}", base)

        out_name = "index.html" if slug == "index" else f"{slug}.html"
        (dest / out_name).write_text(rendered, encoding="utf-8")

        if slug != "404":
            all_entries.extend(search_entries(page, content))

    # Assets and downloadable artifacts
    shutil.copytree(SITE / "assets", dest / "assets", dirs_exist_ok=True)
    for name in ("AGENTS.md", "AGENTS.sha256", "PROJECT.template.md"):
        shutil.copy2(ROOT / name, dest / name)
    (dest / ".nojekyll").write_text("", encoding="utf-8")

    # Search index
    (dest / "search-index.json").write_text(
        json.dumps(all_entries, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Sitemap and robots
    urls = [
        BASE_URL + ("" if p["slug"] == "index" else f'{p["slug"]}.html')
        for p in pages
        if p.get("sitemap") is not False
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (dest / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (dest / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE_URL}sitemap.xml\n",
        encoding="utf-8",
    )


def compare_trees(expected: Path, actual: Path) -> list[str]:
    problems: list[str] = []
    exp_files = {p.relative_to(expected) for p in expected.rglob("*") if p.is_file()}
    act_files = {p.relative_to(actual) for p in actual.rglob("*") if p.is_file()}
    for rel in sorted(exp_files - act_files):
        problems.append(f"missing from docs/: {rel}")
    for rel in sorted(act_files - exp_files):
        problems.append(f"unexpected in docs/: {rel}")
    for rel in sorted(exp_files & act_files):
        if not filecmp.cmp(expected / rel, actual / rel, shallow=False):
            problems.append(f"differs: {rel}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verify docs/ is current")
    args = parser.parse_args()

    if not args.check:
        if DOCS.exists():
            shutil.rmtree(DOCS)
        build(DOCS)
        print(f"built {len(list(DOCS.rglob('*')))} paths into docs/")
        return 0

    if not DOCS.exists():
        print("docs/ does not exist; run make build", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        tmp_docs = Path(tmp) / "docs"
        build(tmp_docs)
        problems = compare_trees(tmp_docs, DOCS)
    if problems:
        print("docs/ is out of date:", file=sys.stderr)
        for p in problems:
            print(" -", p, file=sys.stderr)
        print("run: make build", file=sys.stderr)
        return 1
    print("docs/ is up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
