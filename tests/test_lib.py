import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import lib  # noqa: E402


class InlineMarkdownTests(unittest.TestCase):
    def test_strong_em_code_and_links(self):
        html = lib.inline_md(
            "A **bold** and *em* with `code` and [link](https://x.test)."
        )
        self.assertIn("<strong>bold</strong>", html)
        self.assertIn("<em>em</em>", html)
        self.assertIn("<code>code</code>", html)
        self.assertIn('<a href="https://x.test">link</a>', html)

    def test_autolink(self):
        self.assertIn(
            '<a href="https://y.test">https://y.test</a>',
            lib.inline_md("<https://y.test>"),
        )

    def test_code_is_not_interpreted_as_markdown(self):
        html = lib.inline_md("`**not bold**`")
        self.assertEqual(html, "<code>**not bold**</code>")

    def test_html_is_escaped(self):
        html = lib.inline_md('<script>alert("x")</script>')
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_link_label_can_contain_code(self):
        html = lib.inline_md("[`AGENTS.md`](https://example.test)")
        self.assertIn('<a href="https://example.test"><code>AGENTS.md</code></a>', html)


class SlugTests(unittest.TestCase):
    def test_section_number_and_punctuation(self):
        self.assertEqual(
            lib.slugify("3.5 Performance, Load & Scalability"),
            "3-5-performance-load-scalability",
        )

    def test_code_and_link_markup_are_removed(self):
        self.assertEqual(lib.slugify("`PROJECT.md` is [here](x)"), "project-md-is-here")

    def test_empty_falls_back(self):
        self.assertEqual(lib.slugify("***"), "section")


class BlockMarkdownTests(unittest.TestCase):
    def test_headings_are_unique_and_anchored(self):
        html = lib.md_to_html("## Same\n\n## Same\n")
        self.assertIn('id="same"', html)
        self.assertIn('id="same-1"', html)
        self.assertEqual(html.count('<a class="anchor"'), 2)

    def test_h1_has_no_anchor(self):
        html = lib.md_to_html("# Title\n")
        self.assertEqual(html, '<h1 id="title">Title</h1>')

    def test_nested_list(self):
        html = lib.md_to_html("- a\n  - b\n- c\n")
        self.assertEqual(html, "<ul><li>a<ul><li>b</li></ul></li><li>c</li></ul>")

    def test_table(self):
        html = lib.md_to_html("| A | B |\n|---|---|\n| 1 | 2 |\n")
        self.assertIn("<table>", html)
        self.assertIn("<th>A</th>", html)
        self.assertIn("<td>2</td>", html)

    def test_task_list(self):
        html = lib.md_to_html("- [x] done\n- [ ] todo\n")
        self.assertIn("checked", html)
        self.assertEqual(html.count('type="checkbox"'), 2)

    def test_fenced_code_is_escaped(self):
        html = lib.md_to_html("```python\nprint('<x>')\n```\n")
        self.assertIn('class="language-python"', html)
        self.assertIn("&lt;x&gt;", html)
        self.assertNotIn("<x>", html)

    def test_blockquote_is_recursive(self):
        html = lib.md_to_html("> **quoted**\n")
        self.assertIn("<blockquote><p><strong>quoted</strong></p></blockquote>", html)

    def test_horizontal_rule(self):
        self.assertEqual(lib.md_to_html("---\n"), "<hr>")

    def test_paragraph_is_joined(self):
        html = lib.md_to_html("one\ntwo\n")
        self.assertEqual(html, "<p>one two</p>")

    def test_empty_input(self):
        self.assertEqual(lib.md_to_html(""), "")


if __name__ == "__main__":
    unittest.main()
