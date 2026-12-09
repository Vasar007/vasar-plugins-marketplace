"""Tests for essentials/dev-essentials/skills/engineering-discipline/scripts/shipped_text_check.py.

Each test pipes a unified diff to the script as a child process, as Rule 3 of the skill does.
The script must report each text of Rule 3 in an added line, and nothing in a removed line or in a notes folder.
"""
import os
import shutil
import sys
import unittest

from support import REPO, run_with_open_stdin, tool_missing
from testkit import ScratchCase, git_init, run

SCRIPT = REPO / "essentials/dev-essentials/skills/engineering-discipline/scripts/shipped_text_check.py"
# One sample for each text of Rule 3, with the rule that it breaks. The notes folders are the two --notes-root values.
NOTES = "docs/notes/task-7"
ARTIFACTS = "pipeline-work"
SAMPLES = {
    f"See {NOTES}/plan.md for the reason.": "notes-path",
    f"Output of {ARTIFACTS}/review.md": "notes-path",
    "The limit is 10 (spec §4.2).": "section-sign",
    "Covers the case of scenario-coverage-gap.md.": "pipeline-file",
    "Read the state from pipeline-state.json first.": "pipeline-file",
    "Added in Stage 3 of the run.": "stage-name",
    "Follows Resolved Question #5.": "resolved-question",
}


def added(path, lines, start=1):
    """A diff of one file with only added lines, as git diff -U0 writes it."""
    body = "".join(f"+{line}\n" for line in lines)
    return f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -0,0 +{start},{len(lines)} @@\n{body}"


def hit_lines(stdout):
    return [line for line in stdout.splitlines() if not line.startswith(("RESULT:", "MORE:", "NOTE:"))]


class ShippedTextCase(ScratchCase):
    def check(self, diff, *options, code=None, cwd=None):
        args = [sys.executable, "-I", SCRIPT, "--notes-root", NOTES, "--notes-root", ARTIFACTS, *options]
        result = run(args, stdin=diff, cwd=cwd or self.tmp)
        if code is not None:
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result


class RuleTests(ShippedTextCase):
    def test_each_text_of_rule_3_in_an_added_line_is_a_hit(self):
        for text, rule in SAMPLES.items():
            with self.subTest(text=text):
                result = self.check(added("src/app.py", ["x = 1", f"# {text}"], start=40), code=1)
                self.assertEqual(hit_lines(result.stdout), [f"src/app.py:41: {rule}: # {text}"])
                self.assertEqual(result.stdout.splitlines()[-1], "RESULT: HITS 1")

    def test_near_misses_are_no_hit(self):
        near = ["class StageName:", "Stages of the build", "Stage the files, then commit.", "stage 3 of a rocket",
                "def f(*args, **kwargs): return g(...rest)", "Resolved questions stay open.", "PreStage 2 hook", "docs/notes/task-70/x",
                "my-docs/notes/task-7/x", "pipeline-workers/", "pipeline-work is a word"]
        result = self.check(added("src/app.py", near), code=0)
        self.assertEqual(result.stdout, "RESULT: CLEAN\n")

    def test_a_removed_line_and_a_context_line_are_no_hit(self):
        diff = ("--- a/src/app.py\n+++ b/src/app.py\n@@ -3,3 +3,2 @@\n"
                " # see §4.2 in the spec\n-# Stage 3 of the plan\n-x = 1\n+x = 2\n")
        result = self.check(diff, code=0)
        self.assertEqual(result.stdout, "RESULT: CLEAN\n")

    def test_a_file_in_a_notes_folder_is_skipped(self):
        diff = added(f"{NOTES}/plan.md", ["Stage 3: see §4"]) + added(f"{ARTIFACTS}/state.md", ["pipeline-state.json"])
        self.assertEqual(self.check(diff, code=0).stdout, "RESULT: CLEAN\n")

    def test_a_file_with_the_name_of_a_notes_folder_as_a_prefix_is_read(self):
        result = self.check(added(f"{ARTIFACTS}-docs/a.md", ["Stage 3"]), code=1)
        self.assertEqual(hit_lines(result.stdout), [f"{ARTIFACTS}-docs/a.md:1: stage-name: Stage 3"])

    def test_one_line_reports_each_rule_once(self):
        line = f"Stage 2 and Stage 3, see §1 and §2 in {NOTES}/a.md and {NOTES}/b.md"
        result = self.check(added("a.md", [line]), code=1)
        rules = [hit.split(": ")[1] for hit in hit_lines(result.stdout)]
        self.assertEqual(rules, ["notes-path", "section-sign", "stage-name"])

    def test_a_folder_path_before_a_full_stop_is_a_hit(self):
        result = self.check(added("a.md", [f"The plan is in {NOTES}.", f"{NOTES}.md is another file"]), code=1)
        self.assertEqual(hit_lines(result.stdout), [f"a.md:1: notes-path: The plan is in {NOTES}."])


class NotesRootTests(ShippedTextCase):
    def test_an_absolute_notes_root_inside_the_folder_skips_its_files_and_matches_both_slashes(self):
        root = str(self.tmp / "notes")
        diff = added("notes/plan.md", ["Stage 3"]) + added("src/a.py", [f"# {root.replace(os.sep, '/')}/plan.md"])
        diff += added("src/b.py", [f"# {root.replace('/', chr(92))}{chr(92)}plan.md"])
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", root], stdin=diff, cwd=self.tmp)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual([line.split(":")[0] for line in hit_lines(result.stdout)], ["src/a.py", "src/b.py"])

    def test_a_notes_root_outside_the_folder_skips_no_file(self):
        outside = self.tmp / "outside"
        work = self.tmp / "work"
        work.mkdir()
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", str(outside)], stdin=added("outside/a.md", ["Stage 3"]),
                     cwd=work)
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_an_absolute_notes_root_inside_the_folder_matches_as_a_path_from_the_folder(self):
        diff = added("src/a.py", ["# see notes/plan.md"])
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", self.tmp / "notes"], stdin=diff, cwd=self.tmp)
        self.assertEqual(hit_lines(result.stdout), ["src/a.py:1: notes-path: # see notes/plan.md"])

    def test_a_drive_path_also_matches_in_its_git_bash_form(self):
        diff = added("a.md", ["Plan: /c/kb/tasks/7/plan.md", "Plan: /d/kb/tasks/7/plan.md"])
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", "C:/kb/tasks/7"], stdin=diff, cwd=self.tmp)
        self.assertEqual(hit_lines(result.stdout), ["a.md:1: notes-path: Plan: /c/kb/tasks/7/plan.md"])

    def test_the_current_folder_as_a_notes_root_is_a_usage_error(self):
        result = self.check(added("a.md", ["run ./gradlew build"]), "--notes-root", ".", code=2)
        self.assertIn("names no folder", result.stderr)

    @unittest.skipUnless(os.name == "nt", "only Windows has a drive letter")
    def test_a_notes_root_on_another_drive_skips_no_file(self):
        drive = "Z:" if not str(self.tmp).upper().startswith("Z:") else "Y:"
        diff = added("notes/a.md", [f"See {drive}/kb/notes/a.md"])
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", f"{drive}/kb/notes"], stdin=diff, cwd=self.tmp)
        self.assertEqual(hit_lines(result.stdout), [f"notes/a.md:1: notes-path: See {drive}/kb/notes/a.md"])

    def test_a_notes_root_in_its_tilde_form_matches_the_full_path(self):
        home = self.tmp / "home"
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
        full = (home / "claude-notes" / "app" / "main").as_posix()
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", "~/claude-notes/app/main"],
                     stdin=added("a.md", [f"See {full}/plan.md"]), cwd=self.tmp, env=env)
        self.assertEqual(hit_lines(result.stdout), [f"a.md:1: notes-path: See {full}/plan.md"])

    def test_a_home_folder_path_also_matches_in_its_tilde_form(self):
        home = self.tmp / "home"
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
        diff = added("a.md", ["Notes are in ~/claude-notes/app/main/plan.md."])
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", str(home / "claude-notes" / "app" / "main")],
                     stdin=diff, cwd=self.tmp, env=env)
        self.assertEqual(hit_lines(result.stdout), ["a.md:1: notes-path: Notes are in ~/claude-notes/app/main/plan.md."])


class DiffFormTests(ShippedTextCase):
    def test_line_numbers_follow_each_hunk_header(self):
        diff = ("--- a/a.md\n+++ b/a.md\n@@ -2 +2 @@\n-old\n+Stage 1\n@@ -10,0 +11,2 @@\n+ok\n+Stage 2\n"
                "--- a/b.md\n+++ b/b.md\n@@ -5,2 +5,3 @@\n ctx\n-gone\n+new\n+Stage 3\n ctx\n")
        result = self.check(diff, code=1)
        self.assertEqual(hit_lines(result.stdout),
                         ["a.md:2: stage-name: Stage 1", "a.md:12: stage-name: Stage 2", "b.md:7: stage-name: Stage 3"])

    def test_an_added_line_that_looks_like_a_header_stays_in_its_file(self):
        diff = "--- a/a.md\n+++ b/a.md\n@@ -0,0 +1,3 @@\n+++ b/other.md\n+@@ -1 +1 @@\n+Stage 4\n"
        result = self.check(diff, code=1)
        self.assertEqual(hit_lines(result.stdout), ["a.md:3: stage-name: Stage 4"])

    def test_a_deleted_file_gives_no_hit(self):
        diff = "--- a/old.md\n+++ /dev/null\n@@ -1,2 +0,0 @@\n-Stage 3\n-§4\n--- a/a.md\n+++ b/a.md\n@@ -1 +1 @@\n-x\n+y\n"
        self.assertEqual(self.check(diff, code=0).stdout, "RESULT: CLEAN\n")

    def test_added_lines_after_a_no_newline_marker_are_read(self):
        diff = ("--- a/a.md\n+++ b/a.md\n@@ -1 +1,2 @@\n-last\n\\ No newline at end of file\n"
                "+last\n+Stage 6\n\\ No newline at end of file\n")
        result = self.check(diff, code=1)
        self.assertEqual(hit_lines(result.stdout), ["a.md:2: stage-name: Stage 6"])

    def test_a_form_feed_or_a_line_separator_in_a_line_keeps_the_count(self):
        diff = "--- a/a.md\n+++ b/a.md\n@@ -0,0 +1,2 @@\n+page\x0cbreak\u2028here\n+Stage 5\r\n"
        result = self.check(diff, code=1)
        self.assertEqual(hit_lines(result.stdout), ["a.md:2: stage-name: Stage 5"])


class MessageFileTests(ShippedTextCase):
    def test_each_line_of_a_message_file_is_read(self):
        message = self.tmp / "msg.txt"
        message.write_text("Fix the limit\n\nSee Resolved Question #2.\n", encoding="utf-8")
        result = self.check("", "--message-file", str(message), code=1)
        self.assertEqual(hit_lines(result.stdout), [f"{message}:3: resolved-question: See Resolved Question #2."])

    def test_a_notes_path_in_a_message_file_is_a_hit(self):
        message = self.tmp / "msg.txt"
        message.write_text(f"Fix the limit\n\nPlan: {NOTES}/plan.md\n", encoding="utf-8")
        result = self.check(added("a.md", ["x"]), "--message-file", str(message), code=1)
        self.assertEqual(hit_lines(result.stdout), [f"{message}:3: notes-path: Plan: {NOTES}/plan.md"])

    def test_with_no_diff_only_the_message_files_are_read(self):
        message = self.tmp / "pr.md"
        message.write_text("Stage 3 of the plan\n", encoding="utf-8")
        result = run_with_open_stdin([sys.executable, "-I", SCRIPT, "--no-diff", "--message-file", str(message)])
        self.assertIsNotNone(result, "With --no-diff, the script waited for stdin.")
        code, stdout, stderr = result
        self.assertEqual(code, 1, stderr)
        self.assertEqual(stdout.splitlines(), [
            "NOTE: no --notes-root, so the script does not search for the path of a notes folder.",
            f"{message}:1: stage-name: Stage 3 of the plan", "RESULT: HITS 1"])

    def test_a_missing_message_file_is_a_usage_error(self):
        result = self.check("", "--message-file", str(self.tmp / "none.txt"), code=2)
        self.assertIn("cannot read --message-file", result.stderr)
        self.assertEqual(result.stdout, "")


class OutputTests(ShippedTextCase):
    def test_many_hits_print_at_most_100_lines_and_the_rest_as_a_count(self):
        result = self.check(added("a.md", [f"Stage {i}" for i in range(130)]), code=1)
        lines = result.stdout.splitlines()
        self.assertEqual(len(hit_lines(result.stdout)), 100)
        self.assertEqual(lines[-2:], ["MORE: 30 hits not shown", "RESULT: HITS 130"])

    def test_a_long_line_is_cut_around_its_match(self):
        result = self.check(added("a.md", ["Stage 3 " + "x" * 300, "word " * 60 + "see Stage 4 here" + " tail" * 40]), code=1)
        first, second = (line.split(": ", 2)[2] for line in hit_lines(result.stdout))
        self.assertEqual((len(first), first[:8], first[-3:]), (160, "Stage 3 ", "..."))
        self.assertEqual((len(second), second[:3], second[-3:]), (160, "...", "..."))
        self.assertIn("see Stage 4 here", second)

    def test_the_hit_lines_stay_inside_a_budget_of_characters(self):
        long_line = "Stage 1 and §2 in scenario-coverage-gap " + "x" * 200
        result = self.check(added("a" * 100 + ".md", [long_line] * 120), code=1)
        hits = hit_lines(result.stdout)
        self.assertLess(len(hits), 100)
        self.assertLessEqual(sum(len(line) + 1 for line in hits), 20000)
        self.assertEqual(result.stdout.splitlines()[-2:], [f"MORE: {360 - len(hits)} hits not shown", "RESULT: HITS 360"])

    def test_text_that_is_no_diff_is_a_usage_error(self):
        result = self.check(" a.md | 2 +-\n 1 file changed, 1 insertion(+), 1 deletion(-)\n", code=2)
        self.assertIn("not a unified diff", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_an_empty_diff_prints_a_note(self):
        result = self.check("", code=0)
        self.assertEqual(result.stdout, "NOTE: the diff on stdin is empty. If the commit has changes, stage them first.\n"
                                        "RESULT: CLEAN\n")

    def test_an_empty_notes_root_is_a_usage_error(self):
        result = self.check("", "--notes-root", "/", code=2)
        self.assertIn("names no folder", result.stderr)


class GitDiffTests(ShippedTextCase):
    def setUp(self):
        if shutil.which("git") is None:
            tool_missing(self, "git not found")
        super().setUp()

    def test_a_staged_diff_from_git_gives_the_paths_that_git_quotes(self):
        repo = git_init(self.tmp / "repo")
        (repo / "keep.md").write_text("one\ntwo\nthree\n", encoding="utf-8")
        run(["git", "-C", repo, "add", "-A"], check=True)
        run(["git", "-C", repo, "commit", "-q", "-m", "base"], check=True)
        (repo / "keep.md").write_text("one\nStage 2 of the plan\nthree\n", encoding="utf-8")
        (repo / "my file.md").write_text("See §3.\n", encoding="utf-8")
        (repo / "café.md").write_text("Resolved Q4\n", encoding="utf-8")
        (repo / "notes").mkdir()
        (repo / "notes" / "plan.md").write_text("Stage 1\n", encoding="utf-8")
        run(["git", "-C", repo, "add", "-A"], check=True)
        diff = run(["git", "-C", repo, "-c", "core.quotepath=true", "diff", "--cached", "-U0", "--no-color", "--no-ext-diff"], check=True).stdout
        result = run([sys.executable, "-I", SCRIPT, "--notes-root", "notes"], stdin=diff, cwd=repo)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(sorted(hit_lines(result.stdout)), [
            "café.md:1: resolved-question: Resolved Q4",
            "keep.md:2: stage-name: Stage 2 of the plan",
            "my file.md:1: section-sign: See §3.",
        ])


if __name__ == "__main__":
    unittest.main()
