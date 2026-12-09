import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_site  # noqa: E402


class BuildSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dest = Path(cls.tmp.name) / "docs"
        build_site.build(cls.dest)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_page_renders(self):
        pages = sorted(path.name for path in self.dest.glob("*.html"))
        self.assertEqual(len(pages), 16)
        self.assertIn("index.html", pages)
        self.assertIn("standard.html", pages)
        self.assertIn("404.html", pages)

    def test_no_unexpanded_placeholders(self):
        for page in self.dest.glob("*.html"):
            with self.subTest(page=page.name):
                self.assertNotIn("{{", page.read_text(encoding="utf-8"))

    def test_downloads_are_byte_identical(self):
        for name in ("AGENTS.md", "AGENTS.sha256", "PROJECT.template.md"):
            with self.subTest(name=name):
                self.assertEqual(
                    (self.dest / name).read_bytes(),
                    (ROOT / name).read_bytes(),
                )

    def test_search_index_is_valid(self):
        index = json.loads((self.dest / "search-index.json").read_text(encoding="utf-8"))
        self.assertIsInstance(index, list)
        self.assertGreater(len(index), 50)
        self.assertTrue(all({"t", "u", "d", "s"} <= set(entry) for entry in index))

    def test_sitemap_and_robots(self):
        sitemap = (self.dest / "sitemap.xml").read_text(encoding="utf-8")
        robots = (self.dest / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("<urlset", sitemap)
        self.assertIn("https://joey727.github.io/agents-md-standard/", sitemap)
        self.assertIn("Sitemap: https://joey727.github.io/agents-md-standard/sitemap.xml", robots)

    def test_workflow_board_is_interactive(self):
        for name in ("index.html", "workflow.html"):
            with self.subTest(page=name):
                html = (self.dest / name).read_text(encoding="utf-8")
                self.assertIn("data-workflow-board", html)
                self.assertEqual(html.count('role="tab"'), 8, name)
                self.assertEqual(html.count('role="tabpanel"'), 1, name)
                self.assertEqual(html.count('aria-selected="true"'), 1, name)
                self.assertIn('aria-selected="true" tabindex="0"', html)
                self.assertIn('aria-labelledby="phase-6"', html)
                self.assertEqual(html.count('id="phase-'), 8, name)
                self.assertIn('id="phase-6"', html)

    def test_committed_docs_are_current(self):
        problems = build_site.compare_trees(self.dest, build_site.DOCS)
        self.assertEqual(problems, [], "\n".join(problems))


class UnitTests(unittest.TestCase):
    def test_plain_strips_tags_and_collapses_space(self):
        self.assertEqual(build_site.plain("<b>a</b>  b\n c"), "a b c")

    def test_expand_includes_replaces_a_line(self):
        tmp = Path(tempfile.mkdtemp())
        original = build_site.SITE
        try:
            (tmp / "part.html").write_text("<p>hi</p>", encoding="utf-8")
            build_site.SITE = tmp
            self.assertEqual(
                build_site.expand_includes("<div>\n{{include:part.html}}\n</div>"),
                "<div>\n<p>hi</p>\n</div>",
            )
        finally:
            build_site.SITE = original
            import shutil
            shutil.rmtree(tmp)

    def test_toc_only_includes_h2_and_h3(self):
        html = (
            '<h2 id="a">A</h2><h3 id="b">B</h3><h1 id="c">C</h1>'
        )
        toc = build_site.render_toc(html)
        self.assertIn('href="#a"', toc)
        self.assertIn('href="#b"', toc)
        self.assertNotIn('href="#c"', toc)

    def test_toc_column_is_scrollable(self):
        css = (ROOT / "site" / "assets" / "site.css").read_text(encoding="utf-8")
        rule = re.search(r"\.toc-col\s*\{([^}]*)\}", css)
        self.assertIsNotNone(rule)
        body = rule.group(1)
        self.assertIn("max-height:", body)
        self.assertIn("overflow-y: auto", body)
        self.assertIn("overscroll-behavior: contain", body)

    def test_heading_label_strips_anchor(self):
        self.assertEqual(
            build_site.heading_label('<h2 id="x">Name<a class="anchor" href="#x">#</a></h2>'),
            "Name",
        )

    def test_snippet_short_text_is_unchanged(self):
        self.assertEqual(build_site.snippet("A short description."), "A short description.")

    def test_snippet_cuts_at_a_word_boundary(self):
        text = "alpha beta gamma delta epsilon zeta eta theta"
        cut = build_site.snippet(text, 16)
        self.assertTrue(cut.endswith("…"))
        self.assertTrue(cut[:-1].endswith("beta"))
        self.assertLessEqual(len(cut), 17)


if __name__ == "__main__":
    unittest.main()
