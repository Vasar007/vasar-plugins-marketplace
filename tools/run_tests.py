"""Run unittest and require evidence that at least one test passed."""
import argparse
import re
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

NO_PASS = 2
SUMMARY = re.compile(rb"^Ran (\d+), passed (\d+), skipped (\d+)\r?$", re.MULTILINE)


class Result(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1


def discovered(folder):
    """The names of the modules that unittest discovery finds: in the folder and in its packages."""
    paths = [path for path in folder.rglob("test*.py")
             if all((parent / "__init__.py").is_file() for parent in path.parents if folder in parent.parents)]
    return [".".join(path.relative_to(folder).with_suffix("").parts) for path in paths]


def run_module(name):
    start = time.monotonic()
    done = subprocess.run([sys.executable, __file__, name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout, time.monotonic() - start


def run_parallel(names, folder, jobs):
    """Run each module in its own process. Print the output of a module when it ends."""
    # The longest modules start first, or one of them runs alone at the end. The file size is a good enough guess.
    names = sorted(names, key=lambda name: -(folder / f"{name.replace('.', '/')}.py").stat().st_size)
    totals, failed, seconds = [0, 0, 0], [], {}
    with ThreadPoolExecutor(jobs) as pool:
        runs = {pool.submit(run_module, name): name for name in names}
        for run in as_completed(runs):
            name = runs[run]
            code, output, seconds[name] = run.result()
            sys.stdout.buffer.write(output)
            sys.stdout.flush()
            counts = SUMMARY.findall(output)
            if counts:
                totals = [total + int(count) for total, count in zip(totals, counts[-1])]
            # A module with only skipped tests is fine if another module passes. A module with no counts crashed.
            if not counts or code not in (0, NO_PASS):
                failed.append(name)
    slowest = sorted(seconds, key=seconds.get, reverse=True)[:5]
    print(f"Slowest modules: {', '.join(f'{name} {seconds[name]:.0f} s' for name in slowest)}")
    if failed:
        print(f"Failed modules: {' '.join(sorted(failed))}")
    return totals, not failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*", help="Test modules in tests/. The default is discovery.")
    parser.add_argument("--jobs", type=int, default=1,
                        help="Run each module in its own process, at most this many at the same time. The default is 1: "
                             "all modules in this process.")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be 1 or more")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    print(f"Revision {revision}. Tests: {' '.join(args.modules) or 'discover -s tests'}", flush=True)
    folder = Path(__file__).resolve().parents[1] / "tests"
    if args.jobs > 1:
        names = list(dict.fromkeys(args.modules)) or discovered(folder)
        missing = [name for name in names if not (folder / f"{name.replace('.', '/')}.py").is_file()]
        if missing:
            parser.error(f"with --jobs, name whole test modules. Not found: {' '.join(missing)}")
        (ran, passed, skipped), successful = run_parallel(names, folder, args.jobs)
    else:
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
        ran, passed, skipped, successful = result.testsRun, result.passed, len(result.skipped), result.wasSuccessful()
    print(f"Ran {ran}, passed {passed}, skipped {skipped}")
    if not successful:
        return 1
    if not passed:
        print("No test passed. Inspect discovery and skips.", file=sys.stderr)
        return NO_PASS
    return 0


if __name__ == "__main__":
    sys.exit(main())
