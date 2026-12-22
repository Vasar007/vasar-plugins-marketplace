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
    def invoke(self, page, *args):
        (self.tmp / "sample.txt").write_bytes(b"one\ntwo")
        (self.tmp / "page.md").write_text(page, encoding="utf-8")
        return run([sys.executable, "-I", SCRIPT, "page.md", "P1", "P2", "P3", *args], cwd=self.tmp)

    def test_complete_table(self):
        result = self.invoke(PAGE.replace("sample.txt:2", "sample.txt:1-2"))
        self.assertEqual(result.returncode, 0)
        self.assertIn("3 points", result.stdout)

    def test_same_count_with_a_duplicate(self):
        result = self.invoke(PAGE.replace("P2", "P3"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("P2: expected one row, found 0", result.stderr)
        self.assertIn("P3: expected one row, found 2", result.stderr)

    def test_examples_are_not_citations(self):
        page = PAGE.replace("Out of scope", "The project uses `node:20`")
        page = page.replace("Reduce cost", "Use `http://localhost:8080`")
        page = page.replace("sample.txt:2`", "sample.txt:2` and `localhost:8080`")
        page = page.replace("Third | candidate |", "Third | candidate | `ghcr.io/org/img:3` and `../other/a.md:2`")
        result = self.invoke(page.replace("---", "-"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("P3:", result.stderr)

    def test_only_a_named_project_can_supply_required_evidence(self):
        project = self.tmp / "another"
        project.mkdir()
        (project / "proof.md").write_bytes(b"first\nsecond")
        page = PAGE.replace("sample.txt:2", "proof.md:2")
        self.assertEqual(self.invoke(page).returncode, 1)
        self.assertEqual(self.invoke(page, "--root", self.tmp, "--root", project).returncode, 0)

    def test_existing_file_above_the_project_root(self):
        project = self.tmp / "project"
        project.mkdir()
        (project / "sample.txt").write_bytes(b"one\ntwo")
        result = self.invoke(PAGE.replace("sample.txt:2", "../sample.txt:2"), "--root", project)
        self.assertEqual(result.returncode, 1)
        self.assertIn("P1: expected a relative project path", result.stderr)

    def test_unknown_id_empty_cell_and_duplicate_inventory(self):
        self.assertIn("P4: unexpected point", self.invoke(PAGE.replace("P2", "P4")).stderr)
        missing = self.invoke(PAGE.replace("Second", ""))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("line 4", missing.stderr)
        duplicate = self.invoke(PAGE, "P1")
        self.assertEqual(duplicate.returncode, 2)
        self.assertIn("inventory repeats an ID", duplicate.stderr)

    def test_bad_evidence(self):
        for evidence in ("sample.txt:3", "sample.txt:0", "../other:1", "missing:1", "none", "sample.txt:2-1"):
            with self.subTest(evidence=evidence):
                result = self.invoke(PAGE.replace("sample.txt:2", evidence))
                self.assertEqual(result.returncode, 1)
                self.assertIn("P1:", result.stderr)
        result = self.invoke(PAGE.replace("sample.txt:1", "sample.txt:1-3"))
        self.assertIn("P3: missing file or line", result.stderr)

    def test_bad_verdict_and_example_only(self):
        self.assertIn("P3: unknown verdict", self.invoke(PAGE.replace("candidate", "unknown")).stderr)
        self.assertIn("P1: expected one row", self.invoke("```\n" + PAGE + "```").stderr)
