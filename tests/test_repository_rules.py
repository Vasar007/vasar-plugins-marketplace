"""Tests for the rules of AGENTS.md and docs/ that no other test checks (issue #452).

- No internal host name and no internal URL in a plugin (AGENTS.md, "Repo conventions").
- No model version in the text of a unit (AGENTS.md, "New and imported units", step 2).
- Each plugin of the marketplace is in the plugin table of README.md (AGENTS.md, "Repo conventions").
- A Python script reads its arguments with argparse (docs/authoring.md, "Conventions").
- Each test module of a script is in the module list of the job test-windows (docs/testing.md, "CI").
"""
import ast
import json
import re
import unittest
from pathlib import PurePosixPath

from support import REPO, VENDORED, tracked_paths, without_vendored

WORKFLOW = REPO / ".github" / "workflows" / "tests.yml"
README = REPO / "README.md"
UNIT_FOLDERS = ("skills", "agents", "commands")
SCRIPT_SUFFIXES = (".py", ".sh", ".ps1", ".mjs")
SCRIPT_FOLDER = re.compile(r"^(?:tools/|[^/]+/[^/]+/(?:skills/[^/]+/)?scripts/)")
# The eval cases of a plugin and the fixtures of the tests hold sample code, not scripts of the repository.
FIXTURE_FOLDER = re.compile(r"^[^/]+/[^/]+/evals/|(?:^|/)fixtures/")


def read_text(path):
    """The text of a tracked file, or None for a file that is not UTF-8 text, such as an image."""
    try:
        return (REPO / path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def plugin_sources():
    """The marketplace entries as {name: source path with no leading ./}."""
    marketplace = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return {entry["name"]: PurePosixPath(entry["source"]).as_posix() for entry in marketplace["plugins"]}


# The test has no list of private words, because the repository is public. So it cannot see the name of a
# workplace or a product, a public-looking internal host such as "wiki.example-corp.com", a host name with no
# scheme and no internal suffix, a host name with an internal suffix but no "//" or "@" before it, or an IPv6 address.
INTERNAL_HOST = {
    "private IPv4 address": re.compile(
        r"(?<![\w.])(?<!Version=)(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}"
        r"|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}|169\.254(?:\.\d{1,3}){2})(?!\w|\.\d)"),
    # A host after "//" or "@", so that code such as "threading.local()" and file names do not match.
    # host.docker.internal is a public name of Docker Desktop.
    "internal domain": re.compile(
        r"(?:(?<=//)|(?<=@))(?!host\.docker\.internal\b)[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*"
        r"\.(?:local|internal|intranet|corp|lan|localdomain|home\.arpa)(?![\w-]|\.\w)", re.IGNORECASE),
    "URL with a host name of one label": re.compile(
        r"\b(?:https?|ftp|wss?)://(?!localhost\b)[a-z0-9_-]+(?=[:/\s\"')>\]]|$)", re.IGNORECASE | re.MULTILINE),
}


def internal_hosts(text):
    """Each internal host in the text, as (line number, kind, match)."""
    return sorted((text.count("\n", 0, m.start()) + 1, kind, m.group(0))
                  for kind, pattern in INTERNAL_HOST.items() for m in pattern.finditer(text))


class InternalHostsTests(unittest.TestCase):
    def test_finds_internal_hosts(self):
        for text, kind in (("Open http://10.20.30.40:8080/app.", "private IPv4 address"),
                           ("Ping 192.168.1.5 first.", "private IPv4 address"),
                           ("The host 172.16.0.9 runs it.", "private IPv4 address"),
                           ("Connect to 10.1.2.3.", "private IPv4 address"),
                           ("Clone git@git.build.internal:team/app.git.", "internal domain"),
                           ("See https://wiki.corp/page.", "internal domain"),
                           ("Open https://Build.CORP/path.", "internal domain"),
                           ("Clone git@Git.Build.Internal:team/app.git.", "internal domain"),
                           ("Use http://jenkins.lan:8080/.", "internal domain"),
                           ("Open http://buildserver/job/1.", "URL with a host name of one label"),
                           ("Open <https://jira>.", "URL with a host name of one label")):
            with self.subTest(text=text):
                self.assertEqual([hit[1] for hit in internal_hosts(text)], [kind])

    def test_allows_public_and_local_text(self):
        text = ("Copy settings.local.json and CLAUDE.local.md.\n"
                "Open http://localhost:5000/ and https://github.com/owner/repo.\n"
                "Version=10.0.0.0 and 1.10.0.1 and 172.32.0.1 and 8.8.8.8.\n"
                "The api.example.com host.\n")
        self.assertEqual(internal_hosts(text), [])

    def test_allows_code_and_file_names_with_internal_words(self):
        for text in ("var zone = TimeZoneInfo.Local;", "Set(DateTimeKind.Local)", "namespace Shop.Internal;",
                     "data = threading.local()", "Copy .env.local first.", "Open http://host.docker.internal:8080/.",
                     "Open http://Host.Docker.Internal:8080/.", "Open https://Build.CORP.example.org/."):
            with self.subTest(text=text):
                self.assertEqual(internal_hosts(text), [])


# A model name with a number after it, for example "Opus 4.5", "claude-sonnet-4-5", "claude-3-5-haiku", or "GPT-4".
MODEL_VERSION = re.compile(
    r"\b(?:opus|sonnet|haiku|fable)[ -]?\d|\bclaude[ -]\d|\bgpt-?\d|\bgemini[ -]\d", re.IGNORECASE)


def model_versions(text):
    """Each model version in the text, as (line number, match)."""
    return [(text.count("\n", 0, m.start()) + 1, m.group(0)) for m in MODEL_VERSION.finditer(text)]


class ModelVersionsTests(unittest.TestCase):
    def test_finds_model_versions(self):
        for text in ("Use Opus 4.5 here.", "Set claude-sonnet-4-5.", "Pick claude-3-5-haiku.", "Run it on Fable 5.",
                     "Compare GPT-4o.", "Run it on Claude 3.7."):
            with self.subTest(text=text):
                self.assertEqual(len(model_versions(text)), 1)

    def test_allows_model_names_with_no_version(self):
        self.assertEqual(model_versions("Use Opus at medium effort, then Fable. Claude Code 2.1 reads it. "
                                        "Set model: sonnet. The opus-plan step."), [])


def matrix_rows(readme):
    """The plugin table of README.md as {plugin name: link path with no leading ./}, from the section "Plugins"."""
    section = re.search(r"^## Plugins\n(.*?)(?=^## |\Z)", readme, re.MULTILINE | re.DOTALL)
    if not section:
        return {}
    rows = re.findall(r"^\| \[`([\w-]+)`\]\(\./([^)]+)\) \|", section.group(1), re.MULTILINE)
    return {name: PurePosixPath(path).as_posix() for name, path in rows}


def argument_problems(source):
    """Each way in which a Python source reads its command-line arguments with no argparse."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"line {exc.lineno}: the file is not valid Python, so the test cannot read it: {exc.msg}"]
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
            if node.module == "sys" and any(alias.name == "argv" for alias in node.names):
                imports.add("sys.argv")

    def is_argv(node):
        return (isinstance(node, ast.Attribute) and node.attr == "argv"
                and isinstance(node.value, ast.Name) and node.value.id == "sys")

    problems = [f"imports {name}" for name in sorted(imports & {"getopt", "optparse"})]
    reads_argv = "sys.argv" in imports or any(is_argv(node) for node in ast.walk(tree))
    if reads_argv and "argparse" not in imports:
        problems.append("reads sys.argv with no argparse")
    # sys.argv[0] is the path of the script, not an argument.
    problems += [f"line {node.lineno}: reads one item of sys.argv" for node in ast.walk(tree)
                 if isinstance(node, ast.Subscript) and is_argv(node.value) and not isinstance(node.slice, ast.Slice)
                 and not (isinstance(node.slice, ast.Constant) and node.slice.value == 0)]
    return problems


class ArgumentProblemsTests(unittest.TestCase):
    def test_finds_parsing_by_hand(self):
        self.assertEqual(argument_problems("import sys\nname = sys.argv[1]\n"),
                         ["reads sys.argv with no argparse", "line 2: reads one item of sys.argv"])
        self.assertEqual(argument_problems("import argparse, sys\nargparse.ArgumentParser()\nx = sys.argv[1]\n"),
                         ["line 3: reads one item of sys.argv"])
        self.assertEqual(argument_problems("from sys import argv\nprint(argv)\n"), ["reads sys.argv with no argparse"])
        self.assertEqual(argument_problems("import getopt\n"), ["imports getopt"])

    def test_allows_argparse_and_text_in_strings(self):
        self.assertEqual(argument_problems("import argparse, sys\n"
                                           "argparse.ArgumentParser().parse_args(sys.argv[1:])\n"), [])
        self.assertEqual(argument_problems("CODE = 'import sys; print(sys.argv[1])'\n"), [])
        self.assertEqual(argument_problems("import unittest\nunittest.main()\n"), [])
        self.assertEqual(argument_problems("import argparse, sys\nprog = sys.argv[0]\n"), [])

    def test_a_file_that_does_not_parse_gets_a_clear_problem(self):
        problems = argument_problems("def broken(:\n")
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith("line 1: the file is not valid Python"), problems)


# The test modules that name a script but are not in the job test-windows, each with the reason.
LINUX_ONLY_MODULES = {
    "test_eval_cases": "It names the scripts only in the built traces of graders, and does not run them.",
    "test_eval_scaffolds": "It runs the scaffolds of the eval cases, which need Bash, git, and .NET as on Linux.",
    "test_tools_wsl": "Its stand-in of wsl.exe needs Linux: flock, unshare, and Linux paths.",
    "evals.test_compare_versions": "It tests tests/evals/compare_versions.py, which is not a plugin script or a "
                                   "tool. It names a tool only in an expected message.",
}


def windows_modules(workflow):
    """The module names that the job test-windows runs, or None if the job has no unittest step."""
    job = re.search(r"^  test-windows:\n(.*?)(?=^  \S|\Z)", workflow, re.MULTILINE | re.DOTALL)
    run = job and re.search(r"^\s*run: python \.\./tools/run_tests\.py (?:--jobs \d+ )?(.+)$", job.group(1), re.MULTILINE)
    return set(run.group(1).split()) if run else None


def names_a_script(text, script_names):
    """True if the text names the file name of one of the scripts."""
    return any(re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", text) for name in script_names)


class NamesAScriptTests(unittest.TestCase):
    def test_finds_the_file_name_of_a_script(self):
        self.assertTrue(names_a_script('SCRIPT = REPO / "tools" / "sample.py"', ["sample.py"]))
        self.assertFalse(names_a_script('"tools/new_sample.py" and "sample.pyc"', ["sample.py"]))


class RepositoryRulesTest(unittest.TestCase):
    def test_plugins_name_no_internal_host(self):
        failures = [f"{path}:{line}: {kind}: {hit}" for path in tracked_paths(*plugin_sources().values(), "README.md")
                    for text in [read_text(path)] if text is not None for line, kind, hit in internal_hosts(text)]
        self.assertEqual(failures, [], "AGENTS.md allows no internal host name and no internal URL in a plugin.")

    def test_units_name_no_model_version(self):
        paths = [path for source in plugin_sources().values()
                 for path in tracked_paths(*(f"{source}/{folder}" for folder in UNIT_FOLDERS))]
        self.assertTrue(paths)
        failures = [f"{path}:{line}: {hit}" for path in paths
                    for text in [read_text(path)] if text is not None for line, hit in model_versions(text)]
        self.assertEqual(failures, [], "AGENTS.md says to leave model versions out of the text of a unit.")

    def test_each_plugin_is_in_the_readme_table(self):
        self.assertEqual(matrix_rows(README.read_text(encoding="utf-8")), plugin_sources(),
                         "Each plugin of marketplace.json needs a row in the table of the section Plugins of "
                         "README.md, with a link to its folder.")

    def test_python_scripts_read_arguments_with_argparse(self):
        paths = [p for p in without_vendored(tracked_paths("*.py")) if not FIXTURE_FOLDER.search(p)]
        self.assertTrue(paths)
        failures = [f"{path}: {problem}" for path in paths
                    for problem in argument_problems((REPO / path).read_text(encoding="utf-8"))]
        self.assertEqual(failures, [], "docs/authoring.md: a Python script reads its arguments with argparse. "
                                       f"The test skips the byte copies in {sorted(VENDORED)} and the fixture folders.")

    def test_each_script_test_runs_on_windows(self):
        modules = windows_modules(WORKFLOW.read_text(encoding="utf-8"))
        self.assertIsNotNone(modules, "The job test-windows has no step that runs the test runner.")
        scripts = [PurePosixPath(p).name for p in tracked_paths()
                   if SCRIPT_FOLDER.match(p) and p.endswith(SCRIPT_SUFFIXES)]
        self.assertTrue(scripts)
        tests = REPO / "tests"
        found = {".".join(path.relative_to(tests).with_suffix("").parts)
                 for path in sorted(tests.glob("test_*.py")) + sorted(tests.glob("evals/test_*.py"))
                 if names_a_script(path.read_text(encoding="utf-8"), scripts)}
        self.assertEqual(sorted(found - modules - set(LINUX_ONLY_MODULES)), [],
                         "Add these modules to the step of the job test-windows in .github/workflows/tests.yml.")
        self.assertEqual(sorted(set(LINUX_ONLY_MODULES) - (found - modules)), [],
                         "Remove these stale entries from LINUX_ONLY_MODULES.")
        self.assertEqual(sorted(m for m in modules if not (tests / f"{m.replace('.', '/')}.py").is_file()), [],
                         "The job test-windows names a module that does not exist.")


if __name__ == "__main__":
    unittest.main()
