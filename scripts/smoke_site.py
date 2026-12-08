#!/usr/bin/env python3
"""Smoke-test the generated site over loopback HTTP.

Static checks catch broken links; this catches the things only a server sees:
a file that is not served, a wrong content type, a page that returns 404, or a
search index that is not valid JSON over the wire.

Usage:
    python3 scripts/smoke_site.py
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def fetch(url: str, timeout: float = 5.0) -> tuple[int, str, bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": "agents-md-smoke/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read()


def main() -> int:
    if not DOCS.is_dir():
        print("docs/ does not exist; run make build", file=sys.stderr)
        return 1

    port = free_port()
    base = f"http://127.0.0.1:{port}/"
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(DOCS)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    errors: list[str] = []
    try:
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                status, _, _ = fetch(base)
                if status == 200:
                    break
            except (urllib.error.URLError, ConnectionError):
                time.sleep(0.1)
        else:
            print("server did not become ready", file=sys.stderr)
            return 1

        pages = sorted(path.name for path in DOCS.glob("*.html"))
        checks = [
            ("", "text/html", "<title>"),
            ("AGENTS.md", None, "# AGENTS.md"),
            ("AGENTS.sha256", None, "AGENTS.md"),
            ("assets/site.css", "css", "--"),
            ("assets/site.js", "javascript", "addEventListener"),
            ("assets/img/logo.svg", "svg", "<svg"),
            ("search-index.json", "json", '"t":'),
            ("sitemap.xml", "xml", "<urlset"),
            ("robots.txt", None, "Sitemap:"),
            (".nojekyll", None, ""),
        ]
        for page in pages:
            checks.append((page, "text/html", "<!doctype html>"))

        for path, expected_type, needle in checks:
            status, content_type, body = fetch(base + path)
            if status != 200:
                errors.append(f"/{path}: HTTP {status}")
                continue
            if expected_type and expected_type not in content_type:
                errors.append(f"/{path}: content type {content_type!r}, expected {expected_type!r}")
            text = body.decode("utf-8", errors="replace")
            if needle and needle not in text:
                errors.append(f"/{path}: missing {needle!r}")

        status, _, body = fetch(base + "search-index.json")
        if status == 200:
            try:
                entries = json.loads(body)
                if not isinstance(entries, list) or not entries:
                    errors.append("search-index.json: not a non-empty list")
            except json.JSONDecodeError as exc:
                errors.append(f"search-index.json: invalid JSON ({exc})")

        missing_status, _, _ = fetch(base + "this-page-does-not-exist.html")
        if missing_status != 404:
            errors.append(f"missing page returned HTTP {missing_status}, expected 404")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()

    for error in errors:
        print(f"error {error}", file=sys.stderr)
    if errors:
        print(f"\n{len(errors)} smoke-test problem(s)", file=sys.stderr)
        return 1
    print(f"smoke test passed: {len(pages)} pages and {len(checks) - len(pages)} assets over HTTP")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
