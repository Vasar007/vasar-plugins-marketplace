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

    def test_jobs_run_the_tests_of_discovery(self):
        self.write("good", "self.assertTrue(True)")
        self.write("skip", "self.skipTest('unsupported')")
        (self.tests / "testkit.py").write_text("HELPER = 1\n", encoding="utf-8")
        for name in ("package", "plain"):
            (self.tests / name).mkdir()
            shutil.copyfile(self.tests / "test_good.py", self.tests / name / "test_inner.py")
        shutil.copyfile(self.tests / "test_good.py", self.tests / "package/__init__.py")
        for args in ((), ("--jobs", "3")):
            with self.subTest(args):
                done = self.invoke(*args)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout.splitlines()[-1], "Ran 4, passed 3, skipped 1")

    def test_jobs_run_the_named_modules_at_the_same_time(self):
        # Each module waits for a file of the other one, so the run passes only if both run together.
        for name, other in (("one", "two"), ("two", "one"), ("extra", "extra")):
            (self.tests / f"test_{name}.py").write_text(
                "import pathlib, time, unittest\n"
                "class Test(unittest.TestCase):\n"
                "    def test_one(self):\n"
                f"        pathlib.Path('{name}.started').touch()\n"
                "        end = time.monotonic() + 20\n"
                f"        while not pathlib.Path('{other}.started').exists():\n"
                "            self.assertLess(time.monotonic(), end)\n"
                "            time.sleep(0.05)\n", encoding="utf-8")
        # CI calls the runner in this way: from tests/, with a relative path and a list of modules.
        done = run([sys.executable, "../tools/run_tests.py", "--jobs", "2", "test_one", "test_two"], cwd=self.tests)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines()[-1], "Ran 2, passed 2, skipped 0")
        self.assertIn("Started test_two\n", done.stdout)

    def test_jobs_report_each_bad_module(self):
        self.write("good", "self.assertTrue(True)")
        self.write("bad", "self.fail('defect')")
        self.write("crash", "print('Ran 1, passed 1, skipped 0', flush=True); __import__('os')._exit(0)")
        # Exit code 2 stands for "no test passed", so it is wrong after a pass.
        self.write("exit", "__import__('atexit').register(__import__('os')._exit, 2)")
        (self.tests / "test_broken.py").write_text("import no_such_module\n", encoding="utf-8")
        done = self.invoke("--jobs", "2")
        self.assertEqual(done.returncode, 1)
        self.assertIn("Failed modules: test_bad test_broken test_crash test_exit\n", done.stdout)
        self.assertIn("defect", done.stdout)

    def test_jobs_fail_if_a_process_has_other_tests(self):
        # The number of tests is the same: test_two in the discovery and test_three in the process of the module.
        self.write("good", "self.assertTrue(True)")
        with (self.tests / "test_good.py").open("a", encoding="utf-8") as module:
            module.write("    if '--jobs' in __import__('sys').argv:\n        def test_two(self): pass\n"
                         "    else:\n        def test_three(self): pass\n")
        done = self.invoke("--jobs", "2")
        self.assertEqual(done.returncode, 1)
        self.assertIn("different tests: test_good.Test.test_three test_good.Test.test_two\n", done.stdout)

    def test_jobs_need_a_pass_and_a_known_module(self):
        self.write("skip", "self.skipTest('unsupported')")
        skipped = self.invoke("--jobs", "2")
        self.assertEqual(skipped.returncode, 2)
        self.assertIn("No test passed", skipped.stderr)
        unknown = self.invoke("--jobs", "2", "test_skip", "test_typo")
        self.assertEqual(unknown.returncode, 1)
        self.assertIn("Failed modules: test_typo", unknown.stdout)
