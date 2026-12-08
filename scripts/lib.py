"""Shared, dependency-free helpers for the AGENTS.md Standard site.

Only the Python standard library is used. Everything here is deterministic so
CI can regenerate the site and diff it against what is committed.
"""

from __future__ import annotations

import html
import re

# ---------------------------------------------------------------------------
# Inline Markdown
# ---------------------------------------------------------------------------

_CODE_RE = re.compile(r"(`+)(.+?)\1", re.S)
_AUTOLINK_RE = re.compile(r"<(https?://[^>\s]+)>")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_STRONG_RE = re.compile(r"\*\*(.+?)\*\*", re.S)
_EM_RE = re.compile(r"(?<!\*)\*([^*\n]+?)\*(?!\*)")


def _esc(text: str) -> str:
    return html.escape(text, quote=False)


def inline_md(text: str) -> str:
    """Render the inline Markdown subset used by AGENTS.md to HTML."""
    codes: list[str] = []
    autos: list[str] = []
    links: list[tuple[str, str]] = []

    def stash_code(m: re.Match) -> str:
        codes.append(_esc(m.group(2)))
        return f"\x00C{len(codes) - 1}\x00"

    text = _CODE_RE.sub(stash_code, text)

    def stash_auto(m: re.Match) -> str:
        url = m.group(1)
        autos.append(f'<a href="{html.escape(url, quote=True)}">{_esc(url)}</a>')
        return f"\x00A{len(autos) - 1}\x00"

    text = _AUTOLINK_RE.sub(stash_auto, text)

    def stash_link(m: re.Match) -> str:
        links.append((m.group(1), m.group(2)))
        return f"\x00L{len(links) - 1}\x00"

    text = _LINK_RE.sub(stash_link, text)
    text = _esc(text)
    text = _STRONG_RE.sub(r"<strong>\1</strong>", text)
    text = _EM_RE.sub(r"<em>\1</em>", text)

    for i, (label, url) in enumerate(links):
        rendered = inline_md(label)
        text = text.replace(
            f"\x00L{i}\x00",
            f'<a href="{html.escape(url, quote=True)}">{rendered}</a>',
        )

    for i, url_html in enumerate(autos):
        text = text.replace(f"\x00A{i}\x00", url_html)
    for i, code in enumerate(codes):
        text = text.replace(f"\x00C{i}\x00", f"<code>{code}</code>")
    return text


# ---------------------------------------------------------------------------
# Block Markdown
# ---------------------------------------------------------------------------

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCE_RE = re.compile(r"^```([\w+-]*)\s*$")
_UL_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_OL_RE = re.compile(r"^(\s*)\d+[.)]\s+(.*)$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?[\s:|-]+\|?\s*$")
_HR_RE = re.compile(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$")
_CHECKBOX_RE = re.compile(r"^\[([ xX])\]\s+(.*)$")

_SLUG_STRIP_RE = re.compile(r"[^a-z0-9]+")


def slugify(text: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_~]", "", text)
    slug = _SLUG_STRIP_RE.sub("-", text.lower()).strip("-")
    return slug or "section"


def _split_table_row(line: str) -> list[str]:
    line = line.strip().strip("|")
    return [cell.strip() for cell in line.split("|")]


def _render_list(items: list[tuple[int, str, str]], pos: int, indent: int, tag: str) -> tuple[str, int]:
    """Render a list level. Returns (html, next_position)."""
    out = [f"<{tag}>"]
    while pos < len(items):
        ind, item_tag, content = items[pos]
        if ind < indent or (ind == indent and item_tag != tag):
            break
        if ind > indent:
            break  # consumed by the parent item below
        pos += 1
        children = ""
        if pos < len(items) and items[pos][0] > indent:
            children, pos = _render_list(items, pos, items[pos][0], items[pos][1])
        checkbox = _CHECKBOX_RE.match(content)
        if checkbox:
            checked = " checked" if checkbox.group(1).lower() == "x" else ""
            inner = (
                f'<input type="checkbox" disabled{checked}> '
                f"{inline_md(checkbox.group(2))}"
            )
            out.append(f'<li class="task">{inner}{children}</li>')
        else:
            out.append(f"<li>{inline_md(content)}{children}</li>")
    out.append(f"</{tag}>")
    return "".join(out), pos


def md_to_html(md: str) -> str:
    """Convert the Markdown subset used by AGENTS.md / docs pages to HTML."""
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    used_ids: dict[str, int] = {}
    i = 0
    n = len(lines)

    def unique_id(raw: str) -> str:
        base = slugify(raw)
        count = used_ids.get(base, 0)
        used_ids[base] = count + 1
        return base if count == 0 else f"{base}-{count}"

    def is_block_start(idx: int) -> bool:
        line = lines[idx]
        if not line.strip():
            return True
        if _HEADING_RE.match(line) or _FENCE_RE.match(line) or _HR_RE.match(line):
            return True
        if _UL_RE.match(line) or _OL_RE.match(line):
            return True
        if line.lstrip().startswith(">"):
            return True
        if (
            "|" in line
            and idx + 1 < n
            and _TABLE_SEP_RE.match(lines[idx + 1])
            and "-" in lines[idx + 1]
        ):
            return True
        return False

    while i < n:
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        fence = _FENCE_RE.match(line)
        if fence:
            lang = fence.group(1) or "text"
            i += 1
            body: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1  # closing fence
            cls = f' class="language-{html.escape(lang, quote=True)}"'
            out.append(
                f'<div class="code-block"><pre><code{cls}>'
                f"{_esc(chr(10).join(body))}</code></pre></div>"
            )
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            raw = heading.group(2)
            hid = unique_id(raw)
            label = inline_md(raw)
            anchor = (
                f'<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a>'
                if level >= 2
                else ""
            )
            out.append(f'<h{level} id="{hid}">{label}{anchor}</h{level}>')
            i += 1
            continue

        if _HR_RE.match(line):
            out.append("<hr>")
            i += 1
            continue

        if (
            "|" in line
            and i + 1 < n
            and _TABLE_SEP_RE.match(lines[i + 1])
            and "-" in lines[i + 1]
        ):
            header = _split_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(_split_table_row(lines[i]))
                i += 1
            head_html = "".join(f"<th>{inline_md(c)}</th>" for c in header)
            body_html = "".join(
                "<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                f"{head_html}</tr></thead><tbody>{body_html}</tbody></table></div>"
            )
            continue

        if line.lstrip().startswith(">"):
            quote: list[str] = []
            while i < n and lines[i].lstrip().startswith(">"):
                quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{md_to_html(chr(10).join(quote))}</blockquote>")
            continue

        if _UL_RE.match(line) or _OL_RE.match(line):
            items: list[tuple[int, str, str]] = []
            start_i = i
            while i < n:
                ul = _UL_RE.match(lines[i])
                ol = _OL_RE.match(lines[i])
                if not ul and not ol:
                    if lines[i].strip() and not is_block_start(i) and items:
                        ind, tag, content = items[-1]
                        items[-1] = (ind, tag, content + " " + lines[i].strip())
                        i += 1
                        continue
                    break
                m = ul or ol
                indent = len(m.group(1).replace("\t", "    "))
                tag = "ul" if ul else "ol"
                items.append((indent, tag, m.group(2).strip()))
                i += 1
            if items:
                html_list, consumed = _render_list(items, 0, items[0][0], items[0][1])
                out.append(html_list)
                # If the renderer stopped early (mixed list types without a blank
                # line), resume parsing at the first unconsumed item.
                if consumed < len(items):
                    i = start_i + consumed
            continue

        para: list[str] = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(i):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline_md(' '.join(para))}</p>")

    return "\n".join(out)
