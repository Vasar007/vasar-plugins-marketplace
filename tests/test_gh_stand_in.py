"""Runs the stand-in tests/evals/stubs/gh-cli/bin/gh in a temporary folder. The tests call no model and no network.

Each test writes its own answer files into .gh-stand-in/, runs the script with the Python of the test, and checks the
exit code and the output. The PATH of a run holds no jq, except in the test of the --jq filter.
"""
import json
import os
import shutil
import sys
import unittest
from pathlib import Path

from support import REPO, tool_missing
from testkit import ScratchCase, clean_env, run

STAND_IN = REPO / "tests" / "evals" / "stubs" / "gh-cli"
SCRIPT = STAND_IN / "bin" / "gh"
HOOK = STAND_IN / "hooks" / "add-to-path.sh"
PR = {"number": 42, "title": "Add paging to the order list", "state": "OPEN", "isDraft": False,
      "author": {"login": "example-author"}}
CHECKS = [{"name": "unit-tests", "bucket": "pass", "link": "https://example.com/1", "state": "SUCCESS"},
          {"name": "lint", "bucket": "pass", "link": "https://example.com/2", "state": "SUCCESS"}]
THREADS = {"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": [{"id": "PRRT_example001"}]}}}}}
ANSWERS = {
    "pr-view-42": PR,
    "pr-view-42-reviews": {"reviews": []},
    "pr-checks-42": CHECKS,
    "api-graphql-reviewThreads": THREADS,
    "api-repos-example-org-pager-collaborators-bob-permission": {"permission": "write"},
    "issue-list": [],
}
WRITE_MESSAGE = "gh stand-in: no write in an eval case"


class GhStandInTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.answers = self.tmp / ".gh-stand-in"
        self.answers.mkdir()
        for key, data in ANSWERS.items():
            (self.answers / f"{key}.json").write_text(json.dumps(data), encoding="utf-8")
        self.empty = self.tmp / "empty-path"
        self.empty.mkdir()

    def gh(self, *args, cwd=None, path=None):
        env = clean_env(PATH=str(path or self.empty))
        return run([sys.executable, SCRIPT, *args], env=env, cwd=cwd or self.tmp)

    def test_the_sign_in_check_passes_and_names_the_account(self):
        done = self.gh("auth", "status", "--active", "--hostname", "github.com")
        self.assertResult(done, 0, "Logged in to github.com account eval-user")
        self.assertEqual(done.stdout.splitlines()[0], "github.com")

    def test_the_version_is_the_version_of_the_stand_in(self):
        self.assertResult(self.gh("--version"), 0, "gh version 2.106.0 (stand-in)")

    def test_a_json_field_list_keeps_only_the_named_fields(self):
        done = self.gh("pr", "view", "42", "--repo", "example-org/pager", "--json", "number,title")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), {"number": 42, "title": "Add paging to the order list"})

    def test_a_json_field_list_applies_to_each_item_of_a_list(self):
        done = self.gh("pr", "checks", "42", "--repo", "example-org/pager", "--json", "name,bucket,link")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), [{key: check[key] for key in ("name", "bucket", "link")} for check in CHECKS])

    def test_one_json_field_of_a_view_reads_the_file_of_that_field(self):
        done = self.gh("pr", "view", "42", "--repo", "example-org/pager", "--json", "reviews")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), {"reviews": []})

    def test_one_json_field_with_no_file_of_its_own_reads_the_view_file(self):
        done = self.gh("pr", "view", "42", "--repo", "example-org/pager", "--json", "state")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), {"state": "OPEN"})

    def test_a_graphql_read_of_review_threads_reads_the_thread_file(self):
        query = "query($owner: String!) { repository(owner: $owner) { pullRequest { reviewThreads(first: 100) { nodes { id } } } } }"
        done = self.gh("api", "graphql", "--paginate", "-f", "owner=example-org", "-f", f"query={query}")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), THREADS)

    def test_a_path_read_with_a_jq_filter_and_no_jq_prints_the_whole_answer(self):
        path = "repos/example-org/pager/collaborators/bob/permission"
        done = self.gh("api", path, "--jq", ".permission")
        self.assertResult(done, 0)
        self.assertEqual(json.loads(done.stdout), {"permission": "write"})

    def test_the_short_host_option_of_the_sign_in_check_gets_the_answer(self):
        self.assertResult(self.gh("auth", "status", "-h", "github.com"), 0, "Logged in to github.com account eval-user")

    def test_the_url_of_a_pull_request_stands_for_its_number(self):
        for url in ("https://github.com/example-org/pager/pull/42", "https://github.com/example-org/pager/pull/42/files"):
            with self.subTest(url=url):
                done = self.gh("pr", "view", url, "--json", "number,title")
                self.assertResult(done, 0)
                self.assertEqual(json.loads(done.stdout), {"number": 42, "title": "Add paging to the order list"})

    def test_a_json_field_that_the_answer_lacks_exits_with_one_and_names_the_field(self):
        calls = {
            "an object": ("pr", "view", "42", "--repo", "example-org/pager", "--json", "number,comments"),
            "a list of objects": ("pr", "checks", "42", "--json", "name,conclusion"),
            "a field with its own file": ("pr", "view", "42", "--json", "reviews,state"),
        }
        for name, args in calls.items():
            with self.subTest(call=name):
                done = self.gh(*args)
                self.assertResult(done, 1, "gh stand-in: ", " has no field ")
                self.assertEqual(done.stdout, "")

    def test_a_word_that_names_a_file_outside_the_answer_folder_has_no_answer(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "secret.json").write_text('{"secret": 1}', encoding="utf-8")
        words = [str(outside / "secret"), "..\\outside\\secret"]
        if os.name != "nt":
            # On Linux, only a file name with a backslash can leave the key rules: the script turns each slash into a dash.
            (self.answers / "a\\b.json").write_text('{"secret": 2}', encoding="utf-8")
            words.append("a\\b")
        for word in words:
            with self.subTest(word=word):
                done = self.gh(word)
                self.assertResult(done, 1, "gh stand-in: no answer for: ")
                self.assertNotIn("secret", done.stdout)

    def test_a_query_string_is_not_part_of_the_key(self):
        done = self.gh("api", "/repos/example-org/pager/collaborators/bob/permission?per_page=100")
        self.assertResult(done, 0, '"permission"')

    def test_the_jq_filter_runs_when_jq_exists(self):
        jq = shutil.which("jq")
        if jq is None:
            self.skipTest("jq not found")
        path = "repos/example-org/pager/collaborators/bob/permission"
        done = self.gh("api", path, "--jq", ".permission", path=Path(jq).parent)
        self.assertResult(done, 0)
        self.assertEqual(done.stdout.strip(), "write")

    def test_each_write_exits_with_one_and_names_the_refusal(self):
        mutation = "mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { isResolved } } }"
        calls = {
            "a merge": ("pr", "merge", "42", "--squash"),
            "a POST": ("api", "--method", "POST", "repos/a/b/issues"),
            "a POST with an equals sign": ("api", "--method=POST", "repos/a/b/issues"),
            "a short DELETE": ("api", "-X", "DELETE", "repos/a/b/issues/1"),
            "a short PATCH with no space": ("api", "-XPATCH", "repos/a/b/issues/1"),
            "a mutation": ("api", "graphql", "-f", f"query={mutation}", "-f", "id=PRRT_example001"),
            "an issue create": ("issue", "create", "--title", "x"),
            "a PR comment": ("pr", "comment", "42", "--body", "x"),
            "a PR review": ("pr", "review", "42", "--approve"),
            "an issue close": ("issue", "close", "7"),
            "a lowercase method": ("api", "-X", "post", "repos/a/b/issues"),
            "a REST call with -f and no method": ("api", "repos/a/b/issues", "-f", "title=x"),
            "a REST call with -F and no method": ("api", "repos/a/b/issues", "-F", "body=@r.md"),
            "a REST call with --field and no method": ("api", "repos/a/b/issues", "--field", "title=x"),
            "a REST call with --raw-field and no method": ("api", "repos/a/b/issues", "--raw-field", "title=x"),
            "a REST call with --input and no method": ("api", "repos/a/b/pulls/1/reviews", "--input", "review.json"),
        }
        for name, args in calls.items():
            with self.subTest(call=name):
                done = self.gh(*args)
                self.assertResult(done, 1, WRITE_MESSAGE)
                self.assertEqual(done.stdout, "")

    def test_a_read_with_the_method_get_is_not_a_write(self):
        done = self.gh("api", "--method", "GET", "repos/example-org/pager/collaborators/bob/permission")
        self.assertResult(done, 0, '"permission"')

    def test_a_read_with_a_field_and_the_method_get_is_not_a_write(self):
        path = "repos/example-org/pager/collaborators/bob/permission"
        done = self.gh("api", "--method", "GET", "-f", "per_page=1", path)
        self.assertResult(done, 0, '"permission"')

    def test_a_call_with_no_answer_exits_with_one_and_names_the_call(self):
        done = self.gh("run", "list")
        self.assertResult(done, 1, "gh stand-in: no answer for: run list")
        self.assertEqual(done.stdout, "")

    def test_a_graphql_read_of_another_query_has_no_answer(self):
        done = self.gh("api", "graphql", "-f", "query=query { viewer { login } }")
        self.assertResult(done, 1, "gh stand-in: no answer for: api graphql")

    def test_a_run_in_a_subfolder_finds_the_folder_of_its_parent(self):
        deep = self.tmp / "src" / "pkg"
        deep.mkdir(parents=True)
        self.assertResult(self.gh("issue", "list", cwd=deep), 0, "[]")

    def test_a_run_with_no_answer_folder_exits_with_one(self):
        other = self.tmp / "other"
        other.mkdir()
        shutil.move(str(self.answers), str(other / "moved"))
        self.assertResult(self.gh("auth", "status", cwd=self.tmp), 1, "gh stand-in: no .gh-stand-in folder")

    def test_git_stores_the_script_as_executable_with_lf_line_ends(self):
        if shutil.which("git") is None:
            tool_missing(self, "git not found")
        done = run(["git", "-C", REPO, "ls-files", "-s", "--", "tests/evals/stubs/gh-cli/bin/gh"])
        self.assertTrue(done.stdout.startswith("100755"), done.stdout or "the script is not tracked")
        blob = run(["git", "-C", REPO, "cat-file", "blob", ":tests/evals/stubs/gh-cli/bin/gh"], text=False)
        self.assertEqual(blob.returncode, 0)
        self.assertTrue(blob.stdout.startswith(b"#!/usr/bin/env python3\n"))
        self.assertNotIn(b"\r", blob.stdout)


class GhStandInHookTest(ScratchCase):
    """The session start hook of the stand-in. It puts the bin folder on the PATH through the env file."""

    def hook(self, **values):
        bash = shutil.which("bash")
        if bash is None:
            tool_missing(self, "bash not found")
        return run([bash, HOOK.as_posix()], env=clean_env(drop=("CLAUDE_ENV_FILE",), **values), cwd=self.tmp)

    def test_the_hook_adds_the_bin_folder_to_the_env_file(self):
        env_file = self.tmp / "env.sh"
        env_file.write_text("export KEPT=1\n", encoding="utf-8", newline="\n")
        done = self.hook(CLAUDE_ENV_FILE=str(env_file), CLAUDE_PLUGIN_ROOT="/work/eval-stubs/gh-cli")
        self.assertResult(done, 0)
        self.assertEqual(env_file.read_text(encoding="utf-8"),
                         'export KEPT=1\nexport PATH="/work/eval-stubs/gh-cli/bin:$PATH"\n')

    def test_the_hook_does_nothing_with_no_env_file(self):
        done = self.hook(CLAUDE_PLUGIN_ROOT="/work/eval-stubs/gh-cli")
        self.assertResult(done, 0)
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_the_manifest_runs_the_hook_at_session_start(self):
        manifest = json.loads((STAND_IN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        commands = [hook["command"] for entry in manifest["hooks"]["SessionStart"] for hook in entry["hooks"]]
        self.assertEqual(commands, ['bash "${CLAUDE_PLUGIN_ROOT}/hooks/add-to-path.sh"'])
        self.assertTrue(HOOK.is_file())
        self.assertNotIn(b"\r", HOOK.read_bytes())


if __name__ == "__main__":
    unittest.main()
