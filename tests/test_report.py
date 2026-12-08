import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "verify-agent-report.py"

VALID_TIER1 = """\
## Summary
Added a null check and a regression test.

## Changes
- src/parse.py: reject an empty key

## Verification
- [x] Lint: passed
- [x] Unit tests: 42 passed
- [ ] Load test: not run, this path has no I/O

## Suggested changes to AGENTS.md
none

## Needs Your Decision
none
"""


class ReportCheckTests(unittest.TestCase):
    def run_report(self, text: str, *args: str) -> subprocess.CompletedProcess:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as handle:
            handle.write(text)
            name = handle.name
        try:
            return subprocess.run(
                [sys.executable, str(SCRIPT), name, *args],
                capture_output=True,
                text=True,
                check=False,
            )
        finally:
            Path(name).unlink()

    def test_valid_tier1(self):
        result = self.run_report(VALID_TIER1, "--tier", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("report structure passed", result.stdout)

    def test_missing_section(self):
        text = VALID_TIER1.replace("## Changes\n- src/parse.py: reject an empty key\n\n", "")
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing section: ## Changes", result.stdout)

    def test_unchecked_item_needs_a_reason(self):
        text = VALID_TIER1.replace(
            "- [ ] Load test: not run, this path has no I/O", "- [ ] Load test"
        )
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unchecked verification item has no reason", result.stdout)

    def test_placeholder_is_rejected(self):
        text = VALID_TIER1.replace("<none>", "") + "\nSee <preview URL>.\n"
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("leftover template placeholder", result.stdout)

    def test_tier2_requires_preview_and_security(self):
        result = self.run_report(VALID_TIER1, "--tier", "2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing section: ## Live Preview & Walkthrough", result.stdout)
        self.assertIn("missing section: ## Security Notes", result.stdout)

    def test_tier_mismatch(self):
        text = VALID_TIER1.replace("## Summary", "- Tier: 2\n\n## Summary")
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("report declares Tier 2", result.stdout)

    def test_secret_is_a_warning_by_default(self):
        fake_key = "AKIA" + "IOSFODNN7EXAMPLE"
        text = VALID_TIER1 + f"\nExample: {fake_key}\n"
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("possible AWS access key", result.stdout)

    def test_secret_fails_in_strict_mode(self):
        fake_key = "AKIA" + "IOSFODNN7EXAMPLE"
        text = VALID_TIER1 + f"\nExample: {fake_key}\n"
        result = self.run_report(text, "--tier", "1", "--strict")
        self.assertEqual(result.returncode, 1)
        self.assertIn("possible AWS access key", result.stdout)

    def test_placeholder_inside_a_fence_is_ignored(self):
        text = VALID_TIER1 + "\n```\n<preview URL>\n```\n"
        result = self.run_report(text, "--tier", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_file_is_usage_error(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "/does/not/exist.md"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
