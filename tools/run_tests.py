"""Run unittest and require evidence that at least one test passed."""
import argparse
import collections
import json
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

NO_PASS = 2
TESTS = Path(__file__).resolve().parents[1] / "tests"


class Result(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1


def collect(modules):
    sys.path.insert(0, str(TESTS))
    loader = unittest.defaultTestLoader
    if not modules:
        return loader.discover(str(TESTS))
    suite = unittest.TestSuite()
    for name in modules:
        group = loader.loadTestsFromName(name)
        if not group.countTestCases():
            sys.exit(f"No tests in {name}")
        suite.addTests(group)
    return suite


def tests_of(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from tests_of(test)
        else:
            yield test


def module_of(test):
    """The module of a test. For a module that does not load, unittest makes one test with the module as its name."""
    module = type(test).__module__
    return test.id().split(".", 3)[3] if module == "unittest.loader" else module


def run_module(name, report):
    print(f"Started {name}", flush=True)
    start = time.monotonic()
    done = subprocess.run([sys.executable, __file__, "--report", report, name],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    # A test can print anything, so the counts come from a file. With no file, the process ended before its last test.
    counts = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else None
    if counts and done.returncode != (0 if counts["passed"] else NO_PASS):
        counts["successful"] = False
    return done.stdout, counts, time.monotonic() - start


def run_parallel(suite, jobs):
    """Run each module in its own process. Print the output of a module when it ends."""
    # The modules with the most tests start first, so that no long module runs alone at the end.
    names = [name for name, _ in collections.Counter(map(module_of, tests_of(suite))).most_common()]
    totals, failed, seconds, ids = collections.Counter(), [], {}, []
    with tempfile.TemporaryDirectory() as reports, ThreadPoolExecutor(jobs) as pool:
        runs = {pool.submit(run_module, name, Path(reports) / f"{name}.json"): name for name in names}
        for run in as_completed(runs):
            output, counts, seconds[runs[run]] = run.result()
            sys.stdout.buffer.write(output)
            sys.stdout.flush()
            if counts:
                ids += counts.pop("ids")
                totals.update(counts)
            if not counts or not counts["successful"]:
                failed.append(runs[run])
    slowest = sorted(seconds, key=seconds.get, reverse=True)[:5]
    print(f"Slowest modules: {', '.join(f'{name} {seconds[name]:.0f} s' for name in slowest)}")
    if failed:
        print(f"Failed modules: {' '.join(sorted(failed))}")
    # A module can give other tests in its own process than in the discovery.
    different = collections.Counter(ids)
    different.subtract(test.id() for test in tests_of(suite))
    different = sorted(name for name, count in different.items() if count)
    if different and not failed:
        print(f"The processes and the discovery have different tests: {' '.join(different)}")
        failed = different
    return {**totals, "successful": not failed}


def run_here(suite):
    ids = [test.id() for test in tests_of(suite)]
    result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    return {"ids": ids, "ran": result.testsRun, "passed": result.passed, "skipped": len(result.skipped),
            "successful": result.wasSuccessful()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*", help="Test modules in tests/. The default is discovery.")
    parser.add_argument("--jobs", type=int, default=1,
                        help="Run each module in its own process, at most this many at the same time. The default is 1: "
                             "all modules in this process.")
    parser.add_argument("--report", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be 1 or more")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    print(f"Revision {revision}. Tests: {' '.join(args.modules) or 'discover -s tests'}", flush=True)
    suite = collect(args.modules)
    counts = run_parallel(suite, args.jobs) if args.jobs > 1 else run_here(suite)
    if args.report:
        args.report.write_text(json.dumps(counts), encoding="utf-8")
    print(f"Ran {counts.get('ran', 0)}, passed {counts.get('passed', 0)}, skipped {counts.get('skipped', 0)}")
    if not counts["successful"]:
        return 1
    if not counts.get("passed"):
        print("No test passed. Inspect discovery and skips.", file=sys.stderr)
        return NO_PASS
    return 0


if __name__ == "__main__":
    sys.exit(main())
