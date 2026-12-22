"""Exercise the runner in a separate repository."""
import shutil
import sys

from support import REPO
from testkit import ScratchCase, git_init, run


class RunnerTests(ScratchCase):
    def setUp(self):
        super().setUp()
        git_init(self.tmp)
        self.script = self.tmp / "tools/run_tests.py"
        self.script.parent.mkdir()
        shutil.copyfile(REPO / "tools/run_tests.py", self.script)
        self.tests = self.tmp / "tests"
        self.tests.mkdir()
        run(["git", "commit", "--allow-empty", "-qm", "base"], cwd=self.tmp, check=True)

    def invoke(self, *args):
        return run([sys.executable, self.script, *args], cwd=self.tmp)

    def write(self, name, body):
        (self.tests / f"test_{name}.py").write_text(
            f"import unittest\nclass Test(unittest.TestCase):\n    def test_one(self): {body}\n", encoding="utf-8")

    def test_empty_and_skips(self):
        self.assertEqual(self.invoke().returncode, 2)
        self.write("skip", "self.skipTest('unsupported')")
        skipped = self.invoke()
        self.assertEqual(skipped.returncode, 2)
        self.assertIn("passed 0, skipped 1", skipped.stdout)

    def test_selection_and_failure(self):
        self.write("good", "self.assertTrue(True)")
        self.write("bad", "self.fail('defect')")
        self.assertEqual(self.invoke().returncode, 1)
        good = self.invoke("test_good")
        self.assertEqual(good.returncode, 0)
        self.assertIn("passed 1", good.stdout)
        self.assertIn(run(["git", "rev-parse", "HEAD"], cwd=self.tmp).stdout.strip(), good.stdout)
        (self.tests / "test_empty.py").touch()
        self.assertNotEqual(self.invoke("test_good", "test_empty").returncode, 0)
