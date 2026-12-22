"""Exercise the point table in a source page."""
import sys

from support import REPO
from testkit import ScratchCase, run

SCRIPT = REPO / "essentials/dev-essentials/skills/research-sources/scripts/check_page.py"
PAGE = """| ID | Point | Verdict | Place or reason |
| --- | --- | --- | --- |
| `P1` | First | `already there` | `sample.txt:2` |
| P2 | Second | no change | Out of scope |
| P3 | Third | candidate | Reduce cost in `sample.txt:1` |
"""


class PageTests(ScratchCase):
    def invoke(self, page):
        (self.tmp / "sample.txt").write_bytes(b"one\ntwo")
        (self.tmp / "page.md").write_text(page, encoding="utf-8")
        return run([sys.executable, "-I", SCRIPT, "page.md", "P1", "P2", "P3"], cwd=self.tmp)

    def test_complete_table(self):
        self.assertIn("3 points", self.invoke(PAGE).stdout)

    def test_same_count_with_a_duplicate(self):
        result = self.invoke(PAGE.replace("P2", "P3"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("P2: expected one row, found 0", result.stderr)
        self.assertIn("P3: expected one row, found 2", result.stderr)

    def test_bad_evidence(self):
        for evidence in ("sample.txt:3", "sample.txt:0", "../other:1", "missing:1", "none"):
            with self.subTest(evidence=evidence):
                self.assertEqual(self.invoke(PAGE.replace("sample.txt:2", evidence)).returncode, 1)

    def test_bad_verdict_and_example_only(self):
        self.assertEqual(self.invoke(PAGE.replace("candidate", "unknown")).returncode, 1)
        self.assertEqual(self.invoke("```\n" + PAGE + "```").returncode, 1)
