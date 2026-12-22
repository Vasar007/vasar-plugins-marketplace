"""Run unittest and require evidence that at least one test passed."""
import argparse
import subprocess
import sys
import unittest
from pathlib import Path


class Result(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*", help="Test modules in tests/. The default is discovery.")
    args = parser.parse_args()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    print(f"Revision {revision}. Tests: {' '.join(args.modules) or 'discover -s tests'}", flush=True)
    folder = Path(__file__).resolve().parents[1] / "tests"
    sys.path.insert(0, str(folder))
    loader = unittest.defaultTestLoader
    if args.modules:
        suite = unittest.TestSuite()
        for name in args.modules:
            group = loader.loadTestsFromName(name)
            if not group.countTestCases():
                sys.exit(f"No tests in {name}")
            suite.addTests(group)
    else:
        suite = loader.discover(str(folder))
    result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    print(f"Ran {result.testsRun}, passed {result.passed}, skipped {len(result.skipped)}")
    if not result.wasSuccessful():
        return 1
    if not result.passed:
        print("No test passed. Inspect discovery and skips.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
