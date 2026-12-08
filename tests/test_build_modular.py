import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_modular  # noqa: E402


class ParseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        cls.preamble, cls.sections = build_modular.parse(cls.md)
        cls.by_number = {section.number: section for section in cls.sections}

    def test_all_fourteen_sections(self):
        self.assertEqual(set(self.by_number), {str(i) for i in range(14)})

    def test_bootstrap_and_gate_subsections(self):
        self.assertEqual(
            [number for number, _, _ in self.by_number["0"].subsections],
            ["0.0", "0.1", "0.2", "0.3", "0.4"],
        )
        self.assertEqual(
            [number for number, _, _ in self.by_number["3"].subsections],
            ["3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7"],
        )

    def test_fenced_headings_are_not_sections(self):
        # The PROJECT.md template and report template contain `##` lines inside
        # fences. They must not become top-level sections.
        raw_04 = self.by_number["0"].subsections[4][2]
        self.assertIn("## Commands", raw_04)
        self.assertNotIn("Commands", self.by_number)


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dest = Path(cls.tmp.name) / "modular"
        build_modular.build(cls.dest)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def h1_count(text: str) -> int:
        count = 0
        in_fence = False
        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence and line.startswith("# "):
                count += 1
        return count

    def test_core_and_modules_exist(self):
        self.assertTrue((self.dest / "AGENTS.md").is_file())
        self.assertTrue((self.dest / "README.md").is_file())
        expected = {
            "bootstrap", "performance", "preview", "code-standards",
            "report", "methodologies", "security", "references",
        }
        found = {path.stem for path in (self.dest / ".agents").glob("*.md")}
        self.assertEqual(found, expected)

    def test_core_is_smaller_than_monolith(self):
        core = (self.dest / "AGENTS.md").stat().st_size
        monolith = (ROOT / "AGENTS.md").stat().st_size
        self.assertLess(core, monolith * 0.6)

    def test_core_has_safety_floor_and_module_map(self):
        core = (self.dest / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("## Safety floor (never optional)", core)
        self.assertIn("## Module map (load only what the task needs)", core)
        self.assertIn(".agents/security.md", core)
        self.assertIn("## 7. Report Format", core)
        self.assertIn("### Tier 1 short form", core)

    def test_moved_text_is_not_duplicated_in_core(self):
        core = (self.dest / "AGENTS.md").read_text(encoding="utf-8")
        self.assertNotIn("Prevent remote code execution and injection", core)
        self.assertNotIn("Write it the way a skilled human would write it", core)
        self.assertNotIn("Use these deliberately", core)
        self.assertNotIn("When facing a design, quality, or performance decision", core)

    def test_security_module_has_one_h1(self):
        text = (self.dest / ".agents" / "security.md").read_text(encoding="utf-8")
        self.assertEqual(self.h1_count(text), 1)
        self.assertIn("## 12.1 Threat model", text)
        self.assertIn("## 12.11 Detection", text)

    def test_every_module_has_one_h1(self):
        for path in (self.dest / ".agents").glob("*.md"):
            with self.subTest(module=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(self.h1_count(text), 1)

    def test_checksum_matches(self):
        text = (self.dest / "AGENTS.md").read_bytes()
        expected = hashlib.sha256(text).hexdigest()
        line = (self.dest / "AGENTS.sha256").read_text(encoding="utf-8").strip()
        self.assertEqual(line, f"{expected}  AGENTS.md")


class ShiftTests(unittest.TestCase):
    def test_shift_leaves_fenced_headings_alone(self):
        lines = ["```", "## not a heading", "```", "### yes"]
        shifted = build_modular.shift_headings(lines, -1)
        self.assertEqual(shifted, ["```", "## not a heading", "```", "## yes"])

    def test_shift_never_goes_below_h1(self):
        self.assertEqual(build_modular.shift_headings(["# top"], -1), ["# top"])


if __name__ == "__main__":
    unittest.main()
