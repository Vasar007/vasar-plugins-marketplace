"""Tests for essentials/dev-essentials/skills/git-worktree-management/scripts/worktree.py.

Each test builds a git repository with a bare remote origin in a temporary folder. Most tests run the script
as a child process, as the skill git-worktree-management does. An empty global git configuration and no system
configuration keep the settings of the machine out of the repository.
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import REPO, load_module, tool_missing
from testkit import ScratchCase, clean_env, git_init, remove_tree, run

SCRIPT = REPO / "essentials/dev-essentials/skills/git-worktree-management/scripts/worktree.py"
wt = load_module("worktree", SCRIPT)
REF = "feature/tasks/1370383-add-export"
SETTINGS = '{"permissions": {}}\n'
TEMPLATE = []
KEYS = ("MODE", "REPO", "REF", "PATH", "CASE", "BASE", "IGNORE", "EXCLUDE", "FETCHED", "MADE", "UPSTREAM", "SETTINGS",
        "INCLUDE", "BRANCH", "HEAD", "FOLDER", "CHANGED", "HIDDEN", "IGNORED", "PRUNE", "REFUSED:", "STEP", "FAILED",
        "LEFT", "REMOVED", "RESULT:")


class WorktreeCase(ScratchCase):
    def setUp(self):
        if shutil.which("git") is None:
            tool_missing(self, "git not found")
        super().setUp()
        # git prints the long form of an 8.3 short name, such as RUNNER~1 in TEMP.
        self.tmp = self.tmp.resolve()
        config = self.tmp / "gitconfig"
        config.write_bytes(b"")
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.repo = self.make_repo(self.tmp / "repo")

    def make_repo(self, path):
        """A copy of the template repository and of its bare remote. The first call builds the template."""
        if not TEMPLATE:
            root = Path(tempfile.mkdtemp()).resolve()
            unittest.addModuleCleanup(remove_tree, root)
            TEMPLATE.append(self.build_repo(root / "repo"))
        origin = path.parent / (path.name + "-origin.git")
        shutil.copytree(TEMPLATE[0], path)
        shutil.copytree(TEMPLATE[0].parent / "repo-origin.git", origin)
        self.git("remote", "set-url", "origin", origin.as_posix(), cwd=path)
        return path

    def build_repo(self, path):
        """A repository with one commit on main, a bare remote origin, and origin/HEAD on main."""
        git_init(path)
        self.git("config", "core.autocrlf", "false", cwd=path)
        self.git("checkout", "-q", "-b", "main", cwd=path)
        self.write("README.md", "readme\n", cwd=path)
        self.write(".gitignore", ".worktrees/\n.claude/settings.local.json\nNotes/\n", cwd=path)
        self.git("add", "-A", cwd=path)
        self.git("commit", "-q", "-m", "base", cwd=path)
        origin = path.parent / (path.name + "-origin.git")
        run(["git", "init", "-q", "--bare", origin], check=True)
        self.git("remote", "add", "origin", origin.as_posix(), cwd=path)
        self.git("push", "-q", "origin", "main", cwd=path)
        self.git("remote", "set-head", "origin", "main", cwd=path)
        return path

    def git(self, *args, cwd=None):
        return run(["git", "-C", cwd or self.repo, *args], check=True).stdout.strip()

    def write(self, rel, text, cwd=None):
        path = (cwd or self.repo) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def commit_all(self, subject, cwd=None):
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-q", "-m", subject, cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd)

    def path(self, ref=REF):
        return self.repo.joinpath(".worktrees", *ref.split("/"))

    def script(self, *args, code=0, cwd=None):
        result = run([sys.executable, "-I", SCRIPT, *args], cwd=cwd or self.repo)
        self.assertResult(result, code)
        for line in result.stdout.splitlines():
            self.assertIn(line.split(" ", 1)[0], KEYS, result.stdout)
        return result.stdout

    def is_listed(self, path):
        out = self.git("worktree", "list", "--porcelain")
        listed = [Path(line[len("worktree "):]).resolve() for line in out.splitlines() if line.startswith("worktree ")]
        return path.resolve() in listed

    def branches(self):
        return self.git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()

    def has_upstream(self, ref):
        return run(["git", "-C", self.repo, "config", "--get", f"branch.{ref}.merge"]).returncode == 0

    def ends_with(self, out, text):
        self.assertTrue(out.rstrip().endswith(text), out)

    def in_process(self, *argv):
        """Run execute() in this process. Return the exit code and stdout."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = wt.execute(wt.parse_args([str(part) for part in argv]))
        return code, out.getvalue()


class CreateTests(WorktreeCase):
    def test_new_branch_starts_at_the_base_and_gets_the_bootstrap(self):
        self.write(".claude/settings.local.json", SETTINGS)
        out = self.script("create", REF, "--base", "main")
        path = self.path()
        for line in ("CASE A: a new branch from origin/main", "BASE main (from --base)", "FETCHED origin main",
                     f"MADE {path}", "UPSTREAM none", "SETTINGS copied .claude/settings.local.json"):
            self.assertIn(line, out.splitlines())
        self.ends_with(out, f"RESULT: CREATED. The worktree of {REF} is at {path}.")
        self.assertTrue(self.is_listed(path))
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=path), self.git("rev-parse", "origin/main"))
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD", cwd=path), REF)
        self.assertFalse(self.has_upstream(REF))
        self.assertFalse((path / "Notes").exists())
        self.assertEqual((path / ".claude" / "settings.local.json").read_text(encoding="utf-8"), SETTINGS)
        self.assertNotIn("worktrees", self.git("status", "--porcelain", "--untracked-files=all"))

    def test_plan_prints_the_steps_and_changes_nothing(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        exclude = self.repo / ".gitignore"
        before = exclude.read_bytes()
        out = self.script("create", REF, "--plan")
        self.assertIn("IGNORE none. No root .gitignore rule ignores .worktrees/", out)
        self.assertNotIn("STEP add", out)
        self.assertIn("STEP git fetch origin main", out)
        self.assertRegex(out, rf"(?m)^STEP git worktree add --no-track -b {re.escape(REF)} .+ refs/remotes/origin/main$")
        self.ends_with(out, "RESULT: READY. Nothing changed. Run again without --plan.")
        out = self.script("create", REF, "--plan", "--add-exclude")
        self.assertIn("STEP add /.worktrees/ to the root .gitignore", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse((self.repo / ".worktrees").exists())
        self.assertEqual(exclude.read_bytes(), before)

    def test_base_comes_from_origin_head(self):
        out = self.script("create", REF)
        self.assertIn("BASE main (from origin/HEAD)", out)

    def test_base_starts_at_the_fetched_commit_of_origin(self):
        other = self.make_repo(self.tmp / "other")
        self.git("remote", "set-url", "origin", (self.tmp / "repo-origin.git").as_posix(), cwd=other)
        self.git("fetch", "-q", "origin", cwd=other)
        self.git("reset", "-q", "--hard", "origin/main", cwd=other)
        self.write("later.txt", "later\n", cwd=other)
        later = self.commit_all("later", cwd=other)
        self.git("push", "-q", "origin", "main", cwd=other)
        self.script("create", REF)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.path()), later)

    def test_no_base_and_no_origin_head_is_refused(self):
        self.git("remote", "set-head", "origin", "--delete")
        out = self.script("create", REF, code=3)
        self.assertIn("REFUSED: origin/HEAD is not set", out)
        self.ends_with(out, "RESULT: REFUSED. Nothing changed.")
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.lexists(self.path()))

    def test_local_branch_keeps_its_commit_and_loses_its_upstream(self):
        self.git("checkout", "-q", "-b", REF)
        self.write("src/a.txt", "a\n")
        work = self.commit_all("work")
        self.git("push", "-q", "-u", "origin", REF)
        self.git("checkout", "-q", "main")
        out = self.script("create", REF, "--base", "main")
        self.assertIn("CASE B: the local branch", out)
        self.assertIn("BASE main not used, because the branch exists", out)
        self.assertNotIn("FETCHED", out)
        self.assertIn(f"UPSTREAM removed, it was refs/heads/{REF}", out)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.path()), work)
        self.assertFalse(self.has_upstream(REF))

    def test_remote_branch_gets_a_local_branch_with_no_upstream(self):
        self.git("checkout", "-q", "-b", REF)
        self.write("src/b.txt", "b\n")
        remote = self.commit_all("remote work")
        self.git("push", "-q", "origin", REF)
        self.git("checkout", "-q", "main")
        self.git("branch", "-q", "-D", REF)
        self.git("update-ref", "-d", f"refs/remotes/origin/{REF}")
        out = self.script("create", REF)
        self.assertIn(f"CASE C: a new local branch from origin/{REF}", out)
        self.assertIn(f"FETCHED origin {REF}", out)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.path()), remote)
        self.assertFalse(self.has_upstream(REF))

    def test_remote_branch_must_match_the_whole_name(self):
        self.git("push", "-q", "origin", f"main:refs/heads/refs/heads/{REF}")
        out = self.script("create", REF)
        self.assertIn("CASE A: a new branch from origin/main", out)

    def test_no_ignore_rule_is_refused_without_add_exclude(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        out = self.script("create", REF, code=3)
        self.assertIn("REFUSED: no root .gitignore rule ignores .worktrees/", out)
        self.assertEqual(self.branches(), ["main"])

    def test_add_exclude_preserves_the_root_ignore_file(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        exclude = self.repo / ".gitignore"
        exclude.write_bytes(b"# no line end at the end")
        out = self.script("create", REF, "--add-exclude")
        self.assertIn(f"EXCLUDE added /.worktrees/ to {exclude}", out)
        self.assertEqual(exclude.read_bytes(), b"# no line end at the end\n/.worktrees/\n")
        self.assertEqual(self.git("status", "--porcelain").strip(), "M .gitignore")

    def test_local_exclude_does_not_replace_a_shared_rule(self):
        self.write(".gitignore", "Notes/\r\n")
        self.write(".git/info/exclude", ".worktrees/\n")
        self.script("create", REF, "--add-exclude")
        self.script("create", "feature/second", "--add-exclude", cwd=self.path())
        self.assertEqual((self.repo / ".gitignore").read_bytes(), b"Notes/\r\n/.worktrees/\r\n")
        self.assertEqual(self.git("status", "--porcelain"), "M .gitignore")

    def test_missing_ignore_file_and_legacy_checkout(self):
        (self.repo / ".gitignore").unlink()
        old = self.repo / ".claude" / "worktrees" / "old"
        self.git("worktree", "add", "-b", "old", str(old))
        self.script("create", REF, "--add-exclude", cwd=old)
        self.assertEqual((self.repo / ".gitignore").read_bytes(), b"/.worktrees/\n")
        self.assertTrue(self.is_listed(old))
        self.assertTrue(self.is_listed(self.path()))

    def test_ignore_rule_for_only_one_child_does_not_cover_the_directory(self):
        self.write(".gitignore", ".worktrees/placeholder\n")
        self.script("create", REF, "--add-exclude")
        self.assertEqual(self.git("check-ignore", ".worktrees/other"), ".worktrees/other")

    def test_existing_rule_names_its_source(self):
        out = self.script("create", REF, "--add-exclude")
        self.assertIn("IGNORE .worktrees/ is ignored by .gitignore:1:.worktrees/", out)
        self.assertNotIn("EXCLUDE", out)

    def test_existing_worktree_and_folder_are_refused(self):
        self.script("create", REF)
        out = self.script("create", REF, code=3)
        self.assertIn("REFUSED: git already lists a worktree at this path", out)
        other = "feature/other"
        self.path(other).mkdir(parents=True)
        out = self.script("create", other, code=3)
        self.assertIn("REFUSED: the folder exists, and git does not list it as a worktree", out)
        self.assertNotIn(other, self.branches())

    def test_branch_checked_out_elsewhere_is_refused(self):
        out = self.script("create", "main", code=3)
        self.assertIn("REFUSED: the branch is checked out in the worktree", out)

    def test_invalid_branch_names_are_refused(self):
        for name in ("-x", "HEAD", "@", "a..b", "x/.y", "a b", "../escape", "a@{-1}", "x.lock", "a\tb", "a/"):
            with self.subTest(name=name):
                out = self.script("create", "--", name, code=3)
                self.assertIn("is not a valid branch name", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse((self.repo / ".worktrees").exists())

    def test_name_that_git_expands_is_refused(self):
        self.git("checkout", "-q", "-b", "previous")
        self.git("checkout", "-q", "main")
        out = self.script("create", "@{-1}", code=3)
        self.assertIn("REFUSED: the branch @{-1} is not a valid branch name", out)
        self.assertFalse((self.repo / ".worktrees").exists())

    def test_link_out_of_the_worktree_folder_is_refused(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        link = self.repo / ".worktrees" / "team"
        link.parent.mkdir(parents=True)
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"no right to make a link: {error}")
        out = self.script("create", "team/x", code=3)
        self.assertIn("is outside .worktrees/", out)
        self.assertEqual(list(outside.iterdir()), [])

    def test_invalid_base_is_refused(self):
        out = self.script("create", REF, "--base", "a..b", code=3)
        self.assertIn("REFUSED: the base a..b is not a valid branch name", out)

    def test_settings_file_of_the_branch_stays(self):
        self.git("checkout", "-q", "-b", REF)
        self.write(".claude/settings.local.json", "branch\n")
        self.git("add", "-f", ".claude/settings.local.json")
        self.git("commit", "-q", "-m", "tracked settings")
        self.git("checkout", "-q", "main")
        self.write(".claude/settings.local.json", "main\n")
        out = self.script("create", REF)
        self.assertIn("SETTINGS the branch has its own .claude/settings.local.json, so it stays", out)
        self.assertEqual((self.path() / ".claude" / "settings.local.json").read_text(encoding="utf-8"), "branch\n")

    def test_settings_file_that_git_does_not_ignore_is_not_copied(self):
        self.write(".gitignore", ".worktrees/\n")
        self.commit_all("no settings rule")
        self.git("push", "-q", "origin", "main")
        self.write(".claude/settings.local.json", SETTINGS)
        out = self.script("create", REF)
        self.assertIn("SETTINGS not copied: git does not ignore .claude/settings.local.json", out)
        self.assertFalse(os.path.lexists(self.path() / ".claude" / "settings.local.json"))
        self.assertIn("RESULT: READY", self.script("remove", REF))

    def test_no_settings_file_in_the_main_worktree(self):
        out = self.script("create", REF)
        self.assertIn("SETTINGS none in the main worktree", out)

    def test_failed_worktree_add_names_what_it_left(self):
        (self.repo / ".git" / "worktrees").write_bytes(b"not a folder")
        out = self.script("create", REF, code=1)
        self.assertRegex(out, r"(?m)^FAILED git worktree add: .+")
        self.assertRegex(out, rf"(?m)^LEFT branch {re.escape(REF)} at [0-9a-f]{{12}}, made by git worktree add -b")
        self.ends_with(out, "RESULT: FAILED. No worktree was made.")
        self.assertNotIn("MADE", out)

    def test_failed_add_of_a_local_branch_leaves_no_branch_line(self):
        self.git("branch", REF)
        (self.repo / ".git" / "worktrees").write_bytes(b"not a folder")
        out = self.script("create", REF, code=1)
        self.assertNotIn("LEFT branch", out)
        self.ends_with(out, "RESULT: FAILED. No worktree was made.")

    def test_failed_ls_remote_changes_nothing(self):
        self.git("remote", "set-url", "origin", (self.tmp / "missing.git").as_posix())
        out = self.script("create", REF, code=1)
        self.assertRegex(out, r"(?m)^FAILED git ls-remote: .+")
        self.ends_with(out, "RESULT: FAILED. Nothing changed.")
        self.assertEqual(self.branches(), ["main"])

    def test_failed_fetch_makes_no_worktree(self):
        real = wt.git_result

        def fake(cwd, *args):
            if args[0] == "fetch":
                return 128, "", "fatal: the network is down"
            return real(cwd, *args)

        with mock.patch.object(wt, "git_result", fake):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("FAILED git fetch: fatal: the network is down", out)
        self.ends_with(out, "RESULT: FAILED. No worktree was made.")
        self.assertFalse(self.is_listed(self.path()))

    def test_failed_bootstrap_step_keeps_the_worktree(self):
        self.write(".claude/settings.local.json", SETTINGS)
        with mock.patch.object(wt.shutil, "copyfile", side_effect=OSError("disk full")):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?m)^FAILED the copy of \.claude/settings\.local\.json: disk full")
        self.assertIn("RESULT: CREATED, BUT BOOTSTRAP STEPS FAILED: 1.", out)
        self.assertTrue(self.is_listed(self.path()))

    def test_repository_path_with_a_space_and_non_ascii_letters(self):
        self.repo = self.make_repo(self.tmp / "my répo")
        out = self.script("create", REF)
        self.assertIn("my répo", out)
        self.assertTrue(self.is_listed(self.path()))

    def test_run_from_a_linked_worktree_uses_the_main_worktree(self):
        self.script("create", REF)
        out = self.script("create", "feature/second", cwd=self.path())
        self.assertIn(f"MADE {self.path('feature/second')}", out)
        self.assertFalse((self.path() / ".worktrees").exists())

    def test_rule_that_starts_with_a_bang_is_not_an_ignore_rule(self):
        self.write(".gitignore", ".*\n!.gitignore\n!.worktrees/\n!.worktrees/**\n")
        self.commit_all("keep the worktree directory visible")
        self.git("push", "-q", "origin", "main")
        exclude = self.repo / ".gitignore"
        before = exclude.read_bytes()
        for extra in ((), ("--add-exclude",), ("--plan",)):
            with self.subTest(extra=extra):
                out = self.script("create", REF, *extra, code=3)
                self.assertIn("REFUSED: the rule .gitignore:4:!.worktrees/** keeps .worktrees/ not ignored", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse((self.repo / ".worktrees").exists())
        self.assertEqual(exclude.read_bytes(), before)

    def test_name_that_differs_only_in_case_is_refused_on_a_file_system_with_no_case(self):
        self.git("branch", "feature/one")
        no_case = self.git("config", "--type=bool", "--default", "false", "core.ignorecase") == "true"
        pairs = (("Main", "the part main of the local branch main differs from Main"),
                 ("Feature/two", "the part feature of the local branch feature/one differs from Feature"))
        for name, twin in pairs:
            with self.subTest(name=name):
                out = self.script("create", name, "--plan", code=3 if no_case else 0)
                if no_case:
                    self.assertIn(f"REFUSED: {twin} only in the case of letters", out)
        self.assertIn("RESULT: READY", self.script("create", "feature/two", "--plan"))
        self.assertIn("RESULT: READY", self.script("create", "fix/One", "--plan"))

    def test_rule_with_a_bang_in_the_global_file_is_fixed_by_the_exclude_line(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        self.git("push", "-q", "origin", "main")
        (self.tmp / "global-ignore").write_bytes(b".*\n!.worktrees/\n!.worktrees/**\n")
        self.git("config", "core.excludesFile", (self.tmp / "global-ignore").as_posix())
        self.assertIn("RESULT: CREATED", self.script("create", REF, "--add-exclude"))
        self.assertEqual(self.git("status", "--porcelain").strip(), "M .gitignore")

    def test_base_that_origin_does_not_have_is_refused(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        exclude = self.repo / ".gitignore"
        before = exclude.read_bytes()
        for extra in (("--plan",), ("--add-exclude",)):
            with self.subTest(extra=extra):
                out = self.script("create", REF, "--base", "nope", *extra, code=3)
                self.assertIn("REFUSED: origin has no branch nope.", out)
        self.assertEqual(exclude.read_bytes(), before)
        self.assertEqual(self.branches(), ["main"])

    def test_base_outside_the_fetch_configuration_is_fetched(self):
        self.git("config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")
        self.git("push", "-q", "origin", "main:refs/heads/develop")
        self.assertNotIn("origin/develop", self.git("branch", "-r"))
        out = self.script("create", REF, "--base", "develop")
        self.assertIn("FETCHED origin develop", out)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.path()), self.git("rev-parse", "main"))

    def test_exclude_file_that_cannot_be_written_is_a_failed_step(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        exclude = self.repo / ".gitignore"
        exclude.unlink()
        exclude.mkdir()
        out = self.script("create", REF, "--add-exclude", code=1)
        self.assertRegex(out, r"(?m)^FAILED the write of the exclude file .+")
        self.ends_with(out, "RESULT: FAILED. No worktree was made.")
        self.assertEqual(self.branches(), ["main"])

    def test_path_inside_another_worktree_is_refused(self):
        self.git("worktree", "add", "-q", "--detach", str(self.path("a")), "main")
        out = self.script("create", "a/b", code=3)
        self.assertIn(f"REFUSED: the path is inside the worktree {self.path('a')}", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.lexists(self.path("a/b")))

    def test_name_that_is_not_printable_is_refused_and_shown_as_json(self):
        for name, shown in (("a\tb", '"a\\tb"'), ("a\u200bb", '"a\\u200bb"')):
            with self.subTest(name=name):
                out = self.script("create", "--", name, code=3)
                self.assertIn(f"REFUSED: the branch {shown} is not a valid branch name", out.splitlines())
        self.assertEqual(self.branches(), ["main"])

    def test_remote_commands_get_a_time_limit(self):
        with mock.patch.object(subprocess, "run") as fake:
            fake.return_value = subprocess.CompletedProcess([], 0, b"", b"")
            for command, seconds in (("ls-remote", wt.REMOTE_SECONDS), ("fetch", wt.REMOTE_SECONDS), ("status", None)):
                wt.git_result(self.repo, command)
                self.assertEqual(fake.call_args.kwargs["timeout"], seconds, command)
                self.assertEqual(f"http.lowSpeedTime={wt.REMOTE_SECONDS}" in fake.call_args.args[0], seconds is not None)
            fake.side_effect = subprocess.TimeoutExpired(["git"], wt.REMOTE_SECONDS)
            self.assertEqual(wt.git_result(self.repo, "fetch", "origin"),
                             (124, "", f"no answer after {wt.REMOTE_SECONDS} seconds"))

    def test_git_gets_no_input_and_no_terminal_prompt(self):
        with mock.patch.object(subprocess, "run") as fake:
            fake.return_value = subprocess.CompletedProcess([], 0, b"", b"")
            wt.git_result(self.repo, "fetch", "origin")
        self.assertEqual(fake.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(fake.call_args.kwargs["stdin"], subprocess.DEVNULL)


class MergeProofTests(WorktreeCase):
    def setUp(self):
        super().setUp()
        self.origin = self.repo.parent / "repo-origin.git"
        self.git("symbolic-ref", "HEAD", "refs/heads/main", cwd=self.origin)
        self.git("worktree", "add", "-q", "-b", REF, self.path())
        self.write("feature", "change\n", cwd=self.path())
        self.head = self.commit_all("feature", cwd=self.path())
        self.write("before", "other change\n")
        self.before = self.commit_all("before the merge")

    def merge(self, method="squash"):
        if method == "merge":
            self.git("merge", "--no-ff", "-m", "merge", REF)
        else:
            self.git("merge", "--squash", REF)
            self.commit_all("squash")
        merged = self.git("rev-parse", "HEAD")
        self.write("after", "later change\n")
        self.commit_all("after the merge")
        self.git("push", "origin", "main")
        return method, self.head, merged, "main"

    def refused(self, record, reason):
        out = self.script("remove", REF, "--merged", *record, "--apply", code=3)
        self.assertIn(reason, out)
        self.assertTrue(self.is_listed(self.path()))
        self.assertTrue(self.path().is_dir())

    def test_squash_uses_its_own_parent_and_neither_command_deletes_the_branch(self):
        record = self.merge()
        refs = self.git("show-ref")
        self.assertIn("RESULT: READY", self.script("remove", REF, "--merged", *record))
        self.assertIn("still uses", self.script("prove", REF, *record, code=3))
        self.assertIn("RESULT: REMOVED", self.script("remove", REF, "--merged", *record, "--apply"))
        self.assertFalse(self.path().exists())
        self.assertIn("RESULT: PROVED", self.script("prove", REF, *record))
        self.assertEqual(self.git("show-ref"), refs)
        self.git("branch", "-f", REF, "main")
        self.assertIn("local branch", self.script("prove", REF, *record, code=3))

    def test_regular_merge_requires_the_exact_second_parent(self):
        record = self.merge("merge")
        self.git("push", "origin", REF)
        self.assertIn("RESULT: READY", self.script("remove", REF, "--merged", *record))
        self.refused(("squash", *record[1:]), "parents")
        self.git("commit", "--allow-empty", "-m", "new", cwd=self.path())
        head = self.git("rev-parse", REF)
        self.git("push", "origin", REF)
        self.refused(("merge", head, *record[2:]), "parents")

    def test_squash_refuses_a_later_commit_and_incomplete_evidence(self):
        record = self.merge()
        self.refused(("merge", *record[1:]), "parents")
        self.refused(("rebase", *record[1:]), "squash")
        self.refused(("squash", self.head[:12], *record[2:]), "full commit IDs")
        self.refused(("squash", self.head, self.git("rev-parse", "main"), "main"), "merge tree")
        self.refused(("squash", self.head, self.head, "main"), "contains the merge")
        self.git("commit", "--allow-empty", "-m", "later", cwd=self.path())
        self.refused(record, "local branch")

    def test_conflict_keeps_the_worktree_and_writes_no_merge_objects_here(self):
        self.write("feature", "different\n")
        self.commit_all("conflicting change")
        self.write("feature", "change\n")
        merged = self.commit_all("manual resolution")
        self.git("push", "origin", "main")
        objects = self.repo / ".git" / "objects"
        files = set(objects.rglob("*"))
        self.refused(("squash", self.head, merged, "main"), "merge tree")
        self.assertEqual(set(objects.rglob("*")), files)

    def test_same_commit_on_another_branch_or_detached_is_not_the_worktree(self):
        record = self.merge()
        self.git("switch", "-c", "other", cwd=self.path())
        self.refused(record, "original path")
        self.assertIn("path remains", self.script("prove", REF, *record, code=3))
        self.git("switch", "--detach", cwd=self.path())
        self.refused(record, "original path")

    def removal_with_late_change(self, change):
        record = self.merge()
        original = subprocess.run
        applied = False

        def change_after_status(command, **kwargs):
            nonlocal applied
            result = original(command, **kwargs)
            if not applied and "--ignored=matching" in command:
                applied = True
                change()
            return result

        with mock.patch.object(subprocess, "run", change_after_status):
            code, out = self.in_process("remove", REF, "--merged", *record, "--apply", "--repo", self.repo)
        self.assertTrue(applied, out)
        self.assertEqual(code, 3, out)
        self.assertTrue(self.is_listed(self.path()))

    def test_branch_switch_after_inspection_prevents_removal(self):
        self.removal_with_late_change(lambda: self.git("switch", "-c", "other", cwd=self.path()))
        self.assertEqual(self.git("branch", "--show-current", cwd=self.path()), "other")

    def test_ignored_file_after_inspection_prevents_removal(self):
        self.removal_with_late_change(lambda: self.write("Notes/late.log", "keep", cwd=self.path()))
        self.assertEqual((self.path() / "Notes/late.log").read_bytes(), b"keep")

    def test_nested_repository_after_first_walk_prevents_removal(self):
        source = self.path() / "src"
        self.write("src/base", "tracked\n", cwd=self.path())
        self.head = self.commit_all("track src", cwd=self.path())
        record = self.merge()
        walk = os.walk

        def add_repo_after_walk(top, **options):
            yield from walk(top, **options)
            if Path(top) == self.path() and not (source / ".git").exists():
                git_init(source)

        with mock.patch.object(os, "walk", add_repo_after_walk):
            code, out = self.in_process("remove", REF, "--merged", *record, "--apply", "--repo", self.repo)
        self.assertEqual(code, 3, out)
        self.assertIn("worktree changed during inspection", out)
        self.assertTrue((source / ".git" / "HEAD").is_file())
        self.assertTrue(self.is_listed(self.path()))

    def test_hidden_edit_after_inspection_prevents_removal(self):
        def hide_edit():
            self.git("update-index", "--assume-unchanged", "README.md", cwd=self.path())
            self.write("README.md", "local edit", cwd=self.path())

        self.removal_with_late_change(hide_edit)
        self.assertEqual((self.path() / "README.md").read_bytes(), b"local edit")

    def test_bisect_still_uses_the_start_branch(self):
        record = self.merge()
        other = self.tmp / "other"
        self.git("worktree", "move", self.path(), other)
        self.git("bisect", "start", cwd=other)
        self.git("switch", "--detach", cwd=other)
        self.assertIn("bisect", self.script("prove", REF, *record, code=3))
        self.assertEqual(self.git("rev-parse", REF), self.head)
        self.git("bisect", "reset", cwd=other)
        self.git("switch", "-c", "another", cwd=other)
        self.git("bisect", "start", cwd=other)
        self.git("switch", "--detach", cwd=other)
        self.assertIn("PROVED", self.script("prove", REF, *record))

    def test_stacked_rebase_holds_a_second_branch(self):
        record = self.merge()
        other = self.tmp / "other"
        self.git("worktree", "move", self.path(), other)
        self.git("switch", "--detach", cwd=other)
        folder = Path(self.git("rev-parse", "--absolute-git-dir", cwd=other)) / "rebase-merge"
        folder.mkdir()
        (folder / "head-name").write_text("refs/heads/above\n", encoding="utf-8")
        updates = folder / "update-refs"
        updates.write_text(f"refs/heads/{REF}\n{self.head}\n{'0' * len(self.head)}\n", encoding="utf-8")
        self.assertIn("rebase", self.script("prove", REF, *record, code=3))
        updates.write_text(f"refs/heads/another\n{self.head}\n{'0' * len(self.head)}\n", encoding="utf-8")
        self.assertIn("PROVED", self.script("prove", REF, *record))
        updates.write_text("refs/heads/above\n", encoding="utf-8")
        self.assertIn("incomplete", self.script("prove", REF, *record, code=3))

    def test_detached_rebase_can_still_use_the_branch(self):
        record = self.merge()
        other = self.tmp / "other"
        self.git("worktree", "move", self.path(), other)
        self.git("switch", "--detach", cwd=other)
        metadata = Path(self.git("rev-parse", "--absolute-git-dir", cwd=other))
        for backend in ("rebase-apply", "rebase-merge"):
            with self.subTest(backend=backend):
                folder = metadata / backend
                folder.mkdir()
                self.assertIn("rebase", self.script("prove", REF, *record, code=3))
                name = folder / "head-name"
                if backend == "rebase-apply":
                    applying = folder / "applying"
                    applying.touch()
                    self.assertIn("PROVED", self.script("prove", REF, *record))
                    applying.unlink()
                name.write_text("detached HEAD\n", encoding="utf-8")
                self.assertIn("PROVED", self.script("prove", REF, *record))
                name.write_text(f"refs/heads/{REF}\n", encoding="utf-8")
                self.assertIn("rebase", self.script("prove", REF, *record, code=3))
                name.write_text("refs/heads/another\n", encoding="utf-8")
                self.assertIn("PROVED", self.script("prove", REF, *record))
                name.unlink()
                folder.rmdir()

    def test_remote_branch_default_and_target_must_match(self):
        record = self.merge()
        self.git("push", "origin", f"main:refs/heads/{REF}")
        self.refused(record, "remote branch")
        self.git("symbolic-ref", "HEAD", f"refs/heads/{REF}", cwd=self.origin)
        self.refused(record, "default branch")
        self.git("symbolic-ref", "HEAD", "refs/heads/main", cwd=self.origin)
        self.git("update-ref", "refs/remotes/origin/main", self.before)
        self.refused(record, "remote target")
        self.git("remote", "set-url", "origin", self.tmp / "missing")
        self.script("remove", REF, "--merged", *record, "--apply", code=2)
        self.assertTrue(self.path().exists())

    def test_in_progress_or_ignored_files_block_cleanup(self):
        record = self.merge()
        metadata = Path(self.git("rev-parse", "--absolute-git-dir", cwd=self.path()))
        marker = metadata / "MERGE_HEAD"
        marker.write_bytes(self.before.encode() + b"\n")
        self.refused(record, "operation is in progress")
        marker.unlink()
        self.write("Notes/draft", "keep this", cwd=self.path())
        self.refused(record, "ignored files")
        self.assertEqual((self.path() / "Notes/draft").read_bytes(), b"keep this")


class RemoveTests(WorktreeCase):
    def setUp(self):
        super().setUp()
        self.script("create", REF)
        (self.path() / "Notes").mkdir()  # An ignored folder, as test data.

    def test_plan_changes_nothing(self):
        out = self.script("remove", REF)
        self.assertIn("MODE REMOVE PLAN: nothing changes", out)
        self.assertIn(f"BRANCH {REF}", out)
        self.assertIn(f"STEP git worktree remove {self.path()}", out)
        self.ends_with(out, "RESULT: READY. Nothing changed. Run again with the same arguments and --apply.")
        self.assertTrue(self.is_listed(self.path()))

    def test_apply_removes_the_worktree_and_keeps_the_branch(self):
        self.write("src/c.txt", "c\n", cwd=self.path())
        work = self.commit_all("work", cwd=self.path())
        out = self.script("remove", REF, "--apply")
        self.assertIn(f"REMOVED {self.path()}", out)
        self.ends_with(out, f"RESULT: REMOVED. The branch {REF} and its commits stay.")
        self.assertFalse(os.path.lexists(self.path()))
        self.assertFalse(self.is_listed(self.path()))
        self.assertEqual(self.git("rev-parse", REF), work)

    def test_detached_worktree_names_no_branch(self):
        self.git("checkout", "-q", "--detach", cwd=self.path())
        out = self.script("remove", REF, "--apply")
        self.assertIn("BRANCH none (detached HEAD)", out)
        head = self.git("rev-parse", "main")[:12]
        self.ends_with(out, f"RESULT: REMOVED. The worktree had no branch. Another ref holds its commit {head}.")

    def test_detached_head_with_its_own_commit_is_refused(self):
        self.git("checkout", "-q", "--detach", cwd=self.path())
        self.write("src/d.txt", "d\n", cwd=self.path())
        work = self.commit_all("work on no branch", cwd=self.path())
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                self.assertIn(f"REFUSED: the detached HEAD {work[:12]} has commits that no branch, tag, or remote "
                              "branch holds: 1.", out)
        self.assertTrue(self.is_listed(self.path()))
        self.git("branch", "keep", work)
        out = self.script("remove", REF, "--apply")
        self.ends_with(out, f"RESULT: REMOVED. The worktree had no branch. Another ref holds its commit {work[:12]}.")
        self.assertEqual(self.git("rev-parse", "keep"), work)

    def test_detached_head_that_a_tag_or_a_remote_branch_holds_is_not_refused(self):
        self.git("checkout", "-q", "--detach", cwd=self.path())
        self.write("src/d.txt", "d\n", cwd=self.path())
        work = self.commit_all("work on no branch", cwd=self.path())
        for ref in ("refs/tags/keep", "refs/remotes/origin/keep"):
            with self.subTest(ref=ref):
                self.git("update-ref", ref, work)
                self.assertIn("RESULT: READY", self.script("remove", REF))
                self.git("update-ref", "-d", ref)

    def test_stale_entry_of_a_nested_worktree_does_not_block_the_removal(self):
        nested = self.path() / "Notes" / "wt"
        self.git("worktree", "add", "-q", "-b", "feature/nested", str(nested), "main")
        shutil.rmtree(nested)
        self.assertIn("RESULT: REMOVED", self.script("remove", REF, "--apply"))

    def test_git_repository_in_an_ignored_folder_is_refused(self):
        notes = self.path() / "Notes"  # The repository ignores Notes/, so git status does not show it.
        clone = notes / "clone"
        run(["git", "clone", "-q", self.repo.parent / "repo-origin.git", clone], check=True)
        self.git("-c", "user.name=T", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "only copy",
                 cwd=clone)
        work = self.git("rev-parse", "HEAD", cwd=clone)
        other = self.make_repo(self.tmp / "other")
        self.git("worktree", "add", "-q", "-b", "other/work", str(notes / "other"), "main", cwd=other)
        self.write("draft.txt", "draft\n", cwd=notes / "other")
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                for name in ("clone", "other"):
                    self.assertIn(f"REFUSED: the folder Notes/{name} is a git repository or a worktree inside this "
                                  "worktree. Move it out first", out)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=clone), work)
        self.assertEqual((notes / "other" / "draft.txt").read_bytes(), b"draft\n")
        self.assertTrue(self.is_listed(self.path()))

    def test_inner_history_in_a_tracked_folder_survives_removal(self):
        source = self.path() / "src"
        self.write("src/base", "tracked\n", cwd=self.path())
        self.commit_all("track src", cwd=self.path())
        git_init(source)
        self.write("only-here", "keep\n", cwd=source)
        tip = self.commit_all("local work", cwd=source)
        (source / "only-here").unlink()
        self.assertEqual(self.git("status", "--porcelain", "--ignored", cwd=self.path()), "")
        for extra in ((), ("--apply",)):
            self.assertIn("REFUSED: the folder src is a git repository", self.script("remove", REF, *extra, code=3))
        self.assertEqual(self.git("show", tip + ":only-here", cwd=source), "keep")
        (source / ".git" / "HEAD").unlink()
        self.assertIn("REFUSED: the folder src is a git repository", self.script("remove", REF, "--apply", code=3))
        self.assertTrue((source / ".git" / "objects").is_dir())
        self.assertTrue(self.is_listed(self.path()))

    def test_nested_worktree_with_no_registration_is_refused(self):
        notes = self.path() / "Notes"
        for depth in ("gone", "deep/er/gone"):
            self.git("worktree", "add", "-q", "-b", f"feature/{depth.replace('/', '-')}", str(notes / depth), "main")
            self.write("draft.txt", "draft\n", cwd=notes / depth)
            shutil.rmtree(self.repo / ".git" / "worktrees" / Path(depth).name)
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                for depth in ("gone", "deep/er/gone"):
                    self.assertIn(f"REFUSED: the folder Notes/{depth} is a git repository or a worktree inside this "
                                  "worktree. Move it out first", out)
        for depth in ("gone", "deep/er/gone"):
            self.assertEqual((notes / depth / "draft.txt").read_bytes(), b"draft\n")
        self.assertTrue(self.is_listed(self.path()))

    def test_ignored_folder_with_no_git_entry_does_not_block_the_removal(self):
        self.write("Notes/deep/er/draft.txt", "draft\n", cwd=self.path())
        self.assertIn("IGNORED Notes/", self.script("remove", REF))
        self.assertIn("RESULT: REMOVED", self.script("remove", REF, "--apply"))
        self.assertFalse(os.path.lexists(self.path()))

    def test_ignored_folder_that_the_walk_cannot_read_is_refused(self):
        def fake_walk(top, onerror=None, **options):
            onerror(PermissionError(13, "denied", os.path.join(top, "Notes", "sub")))
            return iter(())

        with mock.patch.object(os, "walk", fake_walk):
            code, out = self.in_process("remove", REF, "--repo", self.repo)
        self.assertEqual(code, 3)
        self.assertIn("REFUSED: the script cannot read the folder Notes/sub, so it cannot look for a git repository "
                      "in it. Look at it first", out)

    def test_bare_repository_in_an_ignored_folder_is_refused(self):
        mirror = self.path() / "Notes" / "mirror.git"
        run(["git", "init", "-q", "--bare", mirror], check=True)
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                self.assertIn("REFUSED: the folder Notes/mirror.git is a git repository or a worktree inside this "
                              "worktree. Move it out first", out)
        self.assertTrue((mirror / "HEAD").is_file())
        (mirror / "HEAD").unlink()
        self.assertIn("REFUSED: the folder Notes/mirror.git", self.script("remove", REF, "--apply", code=3))
        self.assertTrue((mirror / "objects").is_dir())

    @unittest.skipUnless(os.name == "nt", "a junction exists only on Windows")
    def test_junction_in_an_ignored_folder_is_not_walked(self):
        run(["git", "init", "-q", self.tmp / "outside" / "deep" / "inner"], check=True)
        link = self.path() / "Notes" / "linked"
        link.parent.mkdir(parents=True, exist_ok=True)
        run(["cmd", "/c", "mklink", "/J", link, self.tmp / "outside"], check=True)
        self.assertIn("RESULT: READY", self.script("remove", REF))

    @unittest.skipUnless(os.name == "nt", "a junction exists only on Windows")
    def test_junction_that_a_rule_ignores_is_not_walked(self):
        run(["git", "init", "-q", self.tmp / "outside" / "inner"], check=True)
        with open(self.repo / ".git" / "info" / "exclude", "a", encoding="utf-8") as handle:
            handle.write("linked/\n")
        run(["cmd", "/c", "mklink", "/J", self.path() / "linked", self.tmp / "outside"], check=True)
        self.assertIn("RESULT: READY", self.script("remove", REF))

    @unittest.skipUnless(os.name == "nt", "a junction exists only on Windows")
    def test_junction_that_git_leaves_gets_a_left_line(self):
        (self.tmp / "outside").mkdir()
        (self.tmp / "outside" / "keep.txt").write_bytes(b"keep\n")
        with open(self.repo / ".git" / "info" / "exclude", "a", encoding="utf-8") as handle:
            handle.write("linked/\n")
        run(["cmd", "/c", "mklink", "/J", self.path() / "linked", self.tmp / "outside"], check=True)
        out = self.script("remove", REF, "--apply")
        self.assertIn(f"LEFT folder {self.path()}", out)
        self.assertNotIn(f"REMOVED {self.path()}", out)
        self.assertEqual((self.tmp / "outside" / "keep.txt").read_bytes(), b"keep\n")

    def test_worktree_that_holds_another_worktree_is_refused(self):
        nested = self.path() / "Notes" / "wt"  # The repository ignores Notes/, so git status does not show it.
        self.git("worktree", "add", "-q", "-b", "feature/nested", str(nested), "main")
        (nested / "draft.txt").write_bytes(b"draft\n")
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                self.assertIn(f"REFUSED: the worktree {nested} is inside this worktree. Remove it first", out)
                self.assertNotIn("is a git repository or a worktree inside", out)
        self.assertEqual((nested / "draft.txt").read_bytes(), b"draft\n")
        self.git("worktree", "remove", "--force", str(nested))
        self.assertIn("RESULT: REMOVED", self.script("remove", REF, "--apply"))

    def test_untracked_file_is_refused_when_the_configuration_hides_it(self):
        self.git("config", "status.showUntrackedFiles", "no")
        self.write("new.txt", "untracked\n", cwd=self.path())
        out = self.script("remove", REF, "--apply", code=3)
        self.assertIn("CHANGED ?? new.txt", out)
        self.assertEqual((self.path() / "new.txt").read_text(encoding="utf-8"), "untracked\n")

    def test_file_with_a_flag_that_hides_its_change_is_refused(self):
        self.write("README.md", "my local value\n", cwd=self.path())
        for flag in ("--skip-worktree", "--assume-unchanged"):
            with self.subTest(flag=flag):
                self.git("update-index", flag, "README.md", cwd=self.path())
                self.assertEqual(self.git("status", "--porcelain", cwd=self.path()), "")
                out = self.script("remove", REF, "--apply", code=3)
                self.assertIn("HIDDEN README.md", out.splitlines())
                self.assertIn("REFUSED: git status does not report a change of the files with the flag skip-worktree "
                              "or assume-unchanged: 1.", out)
                self.git("update-index", "--no-skip-worktree", "--no-assume-unchanged", "README.md", cwd=self.path())
        self.assertEqual((self.path() / "README.md").read_text(encoding="utf-8"), "my local value\n")

    def test_flagged_file_that_is_not_in_the_folder_does_not_block_the_removal(self):
        self.git("update-index", "--skip-worktree", "README.md", cwd=self.path())
        (self.path() / "README.md").unlink()
        self.assertIn("RESULT: REMOVED", self.script("remove", REF, "--apply"))

    @unittest.skipIf(os.name == "nt" or sys.platform == "darwin", "the file system takes only names in Unicode")
    def test_file_name_that_is_not_utf8_is_shown_as_json(self):
        (self.path() / os.fsdecode(b"bad\xffname.txt")).write_bytes(b"x\n")
        out = self.script("remove", REF, code=3)
        self.assertIn('CHANGED "?? bad\\udcffname.txt"', out.splitlines())

    def test_changes_are_refused_in_both_modes(self):
        self.write("new.txt", "untracked\n", cwd=self.path())
        self.write("README.md", "changed\n", cwd=self.path())
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("remove", REF, *extra, code=3)
                self.assertIn("CHANGED  M README.md", out)
                self.assertIn("CHANGED ?? new.txt", out)
                self.assertIn("REFUSED: the worktree has changes or untracked files: 2.", out)
                self.assertNotIn("STEP", out)
                self.assertEqual([line for line in out.splitlines() if line.startswith("IGNORED")], ["IGNORED Notes/"])
        self.assertTrue(self.is_listed(self.path()))
        self.assertEqual((self.path() / "new.txt").read_text(encoding="utf-8"), "untracked\n")

    def test_ignored_files_are_named_before_the_removal(self):
        self.write("Notes/plan.md", "plan\n", cwd=self.path())
        out = self.script("remove", REF)
        self.assertIn("IGNORED Notes/", out.splitlines())
        self.assertIn("RESULT: READY", out)

    def test_missing_folder_is_removed_without_force(self):
        shutil.rmtree(self.path())
        out = self.script("remove", REF, "--apply")
        self.assertIn("FOLDER missing. git still lists the worktree", out)
        self.assertIn("RESULT: REMOVED", out)
        self.assertFalse(self.is_listed(self.path()))

    def test_locked_worktree_is_refused(self):
        self.git("worktree", "lock", "--reason", "on a disk", str(self.path()))
        out = self.script("remove", REF, "--apply", code=3)
        self.assertIn("REFUSED: the worktree is locked (on a disk). Run git worktree unlock first", out)
        self.assertTrue(self.is_listed(self.path()))

    def test_folder_that_git_does_not_list_is_kept(self):
        orphan = self.path("feature/orphan")
        orphan.mkdir(parents=True)
        (orphan / "draft.md").write_bytes(b"draft\n")
        out = self.script("remove", "feature/orphan", "--apply", code=3)
        self.assertIn("REFUSED: git does not list this folder as a worktree. The script does not delete it", out)
        self.assertTrue((orphan / "draft.md").is_file())

    def test_unknown_branch_is_refused(self):
        out = self.script("remove", "feature/none", "--apply", code=3)
        self.assertIn("REFUSED: no worktree is at this path", out)

    def test_worktree_outside_the_folder_is_never_removed(self):
        outside = self.tmp / "outside"
        self.git("worktree", "add", "-q", "-b", "feature/outside", str(outside), "main")
        out = self.script("remove", "feature/outside", "--apply", code=3)
        self.assertIn("REFUSED: no worktree is at this path", out)
        self.assertTrue(self.is_listed(outside))

    def test_run_from_inside_the_worktree_is_refused(self):
        for folder in (self.path(), self.path() / "Notes"):
            with self.subTest(folder=folder):
                out = self.script("remove", REF, "--apply", code=3, cwd=folder)
                self.assertIn("REFUSED: the current folder is inside the worktree", out)
        self.assertTrue(self.is_listed(self.path()))

    def test_failed_removal_names_what_is_left(self):
        real = wt.git_result
        calls = []

        def fake(cwd, *args):
            if args[:2] == ("worktree", "remove"):
                calls.append(args)
                return 128, "", "fatal: Permission denied"
            return real(cwd, *args)

        with mock.patch.object(wt, "git_result", fake):
            code, out = self.in_process("remove", REF, "--apply", "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertEqual(calls, [("worktree", "remove", str(self.path()))])
        self.assertIn("FAILED git worktree remove: fatal: Permission denied", out)
        self.assertIn(f"LEFT folder {self.path()}", out)
        self.assertIn(f"LEFT worktree {self.path()}, which git lists", out)
        self.ends_with(out, "RESULT: FAILED. Read the LEFT lines.")

    def test_output_is_short_for_an_agent(self):
        for number in range(wt.MAX_PATHS + 5):
            self.write(f"new{number:02}.txt", "x\n", cwd=self.path())
        out = self.script("remove", REF, code=3)
        self.assertEqual(out.count("CHANGED ?? new"), wt.MAX_PATHS)
        self.assertIn("CHANGED ... 5 more", out)
        with mock.patch.object(wt, "LINE_CHARS", 60):
            code, out = self.in_process("remove", REF, "--repo", self.repo)
        self.assertEqual(code, 3, out)
        self.assertIn("more characters", out)
        lines = out.splitlines()
        self.assertIn(f"PATH {self.path()}", lines)
        self.assertTrue(all(len(line) <= 60 + 30 for line in lines if not line.startswith("PATH ")), out)


class PruneTests(WorktreeCase):
    def test_nothing_to_prune(self):
        out = self.script("prune", "--apply")
        self.ends_with(out, "RESULT: NOTHING TO PRUNE. Nothing changed.")

    def test_plan_lists_the_stale_entry_and_apply_prunes_it(self):
        self.script("create", REF)
        shutil.rmtree(self.path())
        out = self.script("prune")
        self.assertRegex(out, rf"(?m)^PRUNE {re.escape(str(self.path()))} \(.+\)$")
        self.assertIn("STEP git worktree prune", out)
        self.ends_with(out, "RESULT: READY. Nothing changed. Run again with the same arguments and --apply.")
        self.assertTrue(self.is_listed(self.path()))
        out = self.script("prune", "--apply")
        self.ends_with(out, "RESULT: PRUNED. Worktrees that git no longer lists: 1.")
        self.assertFalse(self.is_listed(self.path()))
        self.assertIn(REF, self.branches())

    def test_stale_entry_outside_the_folder_is_refused(self):
        self.script("create", REF)
        shutil.rmtree(self.path())
        for number, outside in enumerate((self.tmp / "outside", self.repo / "build" / "wt")):
            with self.subTest(outside=outside):
                self.git("worktree", "add", "-q", "-b", f"feature/outside-{number}", str(outside), "main")
                shutil.rmtree(outside)
                for extra in ((), ("--apply",)):
                    out = self.script("prune", *extra, code=3)
                    self.assertIn(f"REFUSED: the entry {outside} is outside .worktrees/", out)
                    self.assertNotIn("STEP", out)
                self.assertTrue(self.is_listed(outside))
                self.git("worktree", "remove", str(outside))
        self.assertTrue(self.is_listed(self.path()))

    def test_stale_entry_with_a_detached_head_and_its_own_commit_is_refused(self):
        self.script("create", REF)
        self.git("checkout", "-q", "--detach", cwd=self.path())
        self.write("src/d.txt", "d\n", cwd=self.path())
        work = self.commit_all("work on no branch", cwd=self.path())
        shutil.rmtree(self.path())
        for extra in ((), ("--apply",)):
            with self.subTest(apply=bool(extra)):
                out = self.script("prune", *extra, code=3)
                self.assertIn(f"REFUSED: the detached HEAD {work[:12]} has commits that no branch, tag, or remote "
                              f"branch holds. Keep them first: git branch <name> {work[:12]}.", out)
                self.assertIn(f"The entry is {self.path()}", out)
        with mock.patch.object(wt, "LINE_CHARS", 100):
            code, out = self.in_process("prune", "--repo", self.repo)
        self.assertEqual(code, 3)
        self.assertIn(f"The entry is {self.path()}\n", out)
        self.assertTrue(self.is_listed(self.path()))
        self.git("branch", "keep", work)
        self.assertIn("RESULT: PRUNED", self.script("prune", "--apply"))

    def test_failed_prune_and_an_entry_that_stays_are_failed_steps(self):
        self.script("create", REF)
        shutil.rmtree(self.path())
        real = wt.git_result
        for answer, lines in (((128, "", "fatal: Permission denied"),
                               ("FAILED git worktree prune: fatal: Permission denied", "RESULT: FAILED.")),
                              ((0, "", ""), (f"LEFT worktree {self.path()}",
                                             "RESULT: FAILED. git still lists each LEFT worktree."))):
            def fake(cwd, *args, answer=answer):
                return answer if args == ("worktree", "prune") else real(cwd, *args)

            with self.subTest(answer=answer), mock.patch.object(wt, "git_result", fake):
                code, out = self.in_process("prune", "--apply", "--repo", self.repo)
                self.assertEqual(code, 1, out)
                self.assertEqual(tuple(out.splitlines()[-2:]), lines)

    def test_refused_lines_have_a_limit_and_a_count(self):
        for number in range(2):
            outside = self.tmp / f"outside-{number}"
            self.git("worktree", "add", "-q", "-b", f"feature/outside-{number}", str(outside), "main")
            shutil.rmtree(outside)
        with mock.patch.object(wt, "MAX_PATHS", 1):
            code, out = self.in_process("prune", "--repo", self.repo)
        self.assertEqual(code, 3, out)
        self.assertEqual(out.count("REFUSED: the entry "), 1)
        self.assertIn("REFUSED: 1 more entries are outside .worktrees/", out)

    def test_locked_stale_entry_is_not_pruned(self):
        self.script("create", REF)
        self.git("worktree", "lock", str(self.path()))
        shutil.rmtree(self.path())
        out = self.script("prune", "--apply")
        self.assertIn("RESULT: NOTHING TO PRUNE", out)
        self.assertTrue(self.is_listed(self.path()))


class SetupTests(WorktreeCase):
    def test_a_subcommand_is_needed(self):
        result = run([sys.executable, "-I", SCRIPT], cwd=self.repo)
        self.assertResult(result, 2, "usage:")

    def test_folder_outside_a_repository_is_a_setup_error(self):
        folder = self.tmp / "plain"
        folder.mkdir()
        result = run([sys.executable, "-I", SCRIPT, "prune", "--repo", folder])
        self.assertResult(result, 2, "error: not inside a git repository")

    def test_bare_repository_is_a_setup_error(self):
        result = run([sys.executable, "-I", SCRIPT, "prune", "--repo", self.tmp / "repo-origin.git"])
        self.assertResult(result, 2, "error: a bare repository has no main worktree")

    def test_missing_git_is_a_setup_error(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        result = run([sys.executable, "-I", SCRIPT, "prune"], cwd=self.repo, env=clean_env(PATH=str(empty)))
        self.assertResult(result, 2, "error: git not found")

    def test_link_at_the_worktrees_folder_is_a_setup_error(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        try:
            (self.repo / ".worktrees").symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"no right to make a link: {error}")
        result = run([sys.executable, "-I", SCRIPT, "create", REF], cwd=self.repo)
        self.assertResult(result, 2, "is not inside the repository")
        self.assertEqual(list(outside.iterdir()), [])

    @unittest.skipIf(os.name == "nt", "a Windows path has no line break")
    def test_repository_path_with_a_line_break_is_a_setup_error(self):
        repo = self.make_repo(self.tmp / "line\nbreak")
        result = run([sys.executable, "-I", SCRIPT, "prune"], cwd=repo)
        self.assertResult(result, 2, "error: the path of the repository has a line break")
        self.assertEqual(result.stdout, "")

    def test_old_git_is_a_setup_error(self):
        real = wt.git_result
        for version, code in (("2.30.9", 2), ("2.31.0", 0), ("3.0.0", 0)):
            def fake(cwd, *args, version=version):
                if args == ("version",):
                    return 0, f"git version {version}\n", ""
                return real(cwd, *args)

            with self.subTest(version=version), mock.patch.object(wt, "git_result", fake):
                self.assertEqual(self.in_process("prune", "--repo", self.repo)[0], code)

    def test_inside_compares_real_paths(self):
        self.assertTrue(wt.inside(self.repo / "a" / "b", self.repo / "a"))
        self.assertFalse(wt.inside(self.repo / "a", self.repo / "a"))
        self.assertFalse(wt.inside(self.repo / "ab", self.repo / "a"))
        self.assertFalse(wt.inside(self.repo / "a" / ".." / "b", self.repo / "a"))
        if os.name == "nt":
            self.assertFalse(wt.inside(Path("D:/x"), Path("C:/x")))


class IncludeTests(WorktreeCase):
    """The bootstrap step that copies the files of .worktreeinclude."""

    def setUp(self):
        super().setUp()
        self.write(".gitignore", ".worktrees/\n.claude/settings.local.json\nNotes/\nlocal/\n*.local.json\n")
        self.commit_all("more ignore rules")
        self.git("push", "-q", "origin", "main")

    def include(self, text):
        self.write(".worktreeinclude", text)
        self.git("add", ".worktreeinclude")
        self.git("commit", "-q", "-m", "include file")
        self.git("push", "-q", "origin", "main")

    def include_lines(self, out):
        return [line for line in out.splitlines() if line.startswith("INCLUDE ")]

    def test_ignored_file_that_the_include_file_names_is_copied(self):
        self.include("local/\n*.local.json\n")
        self.write("local/test config.json", "secret\n")
        self.write("src/app.local.json", "{}\n")
        self.write("Notes/plan.md", "the include file does not name this file\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out), ["INCLUDE copied local/test config.json",
                                                   "INCLUDE copied src/app.local.json"])
        self.assertEqual((self.path() / "local" / "test config.json").read_text(encoding="utf-8"), "secret\n")
        self.assertEqual((self.path() / "src" / "app.local.json").read_text(encoding="utf-8"), "{}\n")
        self.assertFalse((self.path() / "Notes").exists())
        self.assertEqual(self.git("status", "--porcelain", cwd=self.path()), "")
        self.ends_with(out, f"RESULT: CREATED. The worktree of {REF} is at {self.path()}.")

    def test_no_include_file_copies_nothing(self):
        self.write("local/config.json", "secret\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out), ["INCLUDE none: the main worktree has no .worktreeinclude"])
        self.assertFalse((self.path() / "local").exists())

    def test_tracked_file_is_not_a_file_of_the_include_file(self):
        self.include("README.md\nlocal/\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out),
                         ["INCLUDE none: .worktreeinclude names no untracked file of the main worktree"])

    def test_file_that_git_does_not_ignore_is_not_copied(self):
        self.include("scratch.txt\n")
        self.write("scratch.txt", "untracked and not ignored\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out),
                         ["INCLUDE skipped scratch.txt: git does not ignore it in the worktree"])
        self.assertFalse((self.path() / "scratch.txt").exists())

    def test_file_of_the_branch_stays(self):
        self.include("local/\n")
        self.git("checkout", "-q", "-b", REF)
        self.write("local/config.json", "branch\n")
        self.git("add", "-f", "local/config.json")
        self.git("commit", "-q", "-m", "tracked configuration")
        self.git("checkout", "-q", "main")
        self.write("local/config.json", "main\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out), ["INCLUDE kept local/config.json: the branch has its own"])
        self.assertEqual((self.path() / "local" / "config.json").read_text(encoding="utf-8"), "branch\n")

    def test_settings_file_belongs_to_the_settings_step(self):
        self.include(".claude/settings.local.json\n")
        self.write(".claude/settings.local.json", SETTINGS)
        out = self.script("create", REF)
        self.assertIn("SETTINGS copied .claude/settings.local.json", out)
        self.assertEqual(self.include_lines(out),
                         ["INCLUDE none: .worktreeinclude names no untracked file of the main worktree"])

    def test_linked_worktree_is_not_a_file_to_copy(self):
        self.include(".worktrees/\nlocal/\n")
        self.write("local/config.json", "secret\n")
        self.script("create", REF)
        out = self.script("create", "feature/second")
        self.assertEqual(self.include_lines(out), ["INCLUDE copied local/config.json"])
        self.assertFalse((self.path("feature/second") / ".worktrees").exists())

    def test_link_is_not_copied(self):
        self.include("local/\n")
        self.write("outside.txt", "target\n", cwd=self.tmp)
        (self.repo / "local").mkdir()
        try:
            (self.repo / "local" / "link.txt").symlink_to(self.tmp / "outside.txt")
        except OSError as error:
            self.skipTest(f"no right to make a link: {error}")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out), ["INCLUDE skipped local/link.txt: not a regular file"])
        self.assertFalse(os.path.lexists(self.path() / "local" / "link.txt"))

    def test_include_lines_have_a_limit_and_a_count(self):
        self.include("local/\n")
        for number in range(wt.MAX_PATHS + 2):
            self.write(f"local/file-{number:02}.txt", "text\n")
        out = self.script("create", REF)
        lines = self.include_lines(out)
        self.assertEqual(len(lines), wt.MAX_PATHS + 1, out)
        self.assertEqual(lines[-1], "INCLUDE ... 2 more")
        self.assertEqual(len(list((self.path() / "local").iterdir())), wt.MAX_PATHS + 2)

    def test_failed_copy_is_a_failed_step_and_the_other_files_are_copied(self):
        self.include("local/\n")
        self.write("local/a.txt", "a\n")
        self.write("local/b.txt", "b\n")
        copy = shutil.copy

        def fake(source, target):
            if source.endswith("a.txt"):
                raise OSError("disk full")
            return copy(source, target)

        with mock.patch.object(wt.shutil, "copy", fake):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?m)^FAILED the copy of local/a\.txt: disk full")
        self.assertIn("INCLUDE copied local/b.txt", out)
        self.assertIn("RESULT: CREATED, BUT BOOTSTRAP STEPS FAILED: 1.", out)

    def test_failed_ignore_check_is_a_failed_step(self):
        self.include("local/\n")
        self.write("local/a.txt", "a\n")
        real = wt.git_result

        def fake(cwd, *args, **options):
            return (128, "", "fatal: broken") if "--stdin" in args else real(cwd, *args, **options)

        with mock.patch.object(wt, "git_result", fake):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("FAILED the ignore test of the files of .worktreeinclude: git check-ignore failed: fatal: broken",
                      out)
        self.assertFalse((self.path() / "local").exists())
        self.assertIn("RESULT: CREATED, BUT BOOTSTRAP STEPS FAILED: 1.", out)

    def test_one_git_process_tests_all_files(self):
        self.include("local/\nscratch.txt\n")
        self.write("local/a.txt", "a\n")
        self.write("local/b c.txt", "b\n")
        self.write("scratch.txt", "untracked and not ignored\n")
        real, calls = wt.git_result, []

        def fake(cwd, *args, **options):
            calls.append(args)
            return real(cwd, *args, **options)

        with mock.patch.object(wt, "git_result", fake):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 0, out)
        self.assertEqual(len([args for args in calls if "--stdin" in args]), 1, calls)
        self.assertEqual(self.include_lines(out), ["INCLUDE copied local/a.txt", "INCLUDE copied local/b c.txt",
                                                   "INCLUDE skipped scratch.txt: git does not ignore it in the worktree"])

    @unittest.skipIf(os.name == "nt", "Windows allows no colon in a file name")
    def test_name_that_starts_with_a_colon_is_a_plain_path(self):
        self.write(".gitignore", ".worktrees/\n*.env\n")
        self.commit_all("ignore the environment files")
        self.include("*.env\n")
        self.write(":!x.env", "x\n")
        self.write("a.env", "a\n")
        out = self.script("create", REF)
        self.assertEqual(self.include_lines(out), ["INCLUDE copied :!x.env", "INCLUDE copied a.env"])

    @unittest.skipIf(os.name == "nt", "Windows has no executable bit")
    def test_copy_keeps_the_executable_bit(self):
        self.include("local/\n")
        self.write("local/env.sh", "#!/bin/sh\n")
        os.chmod(self.repo / "local" / "env.sh", 0o755)
        self.script("create", REF)
        self.assertTrue(os.access(self.path() / "local" / "env.sh", os.X_OK))

    def test_failed_list_of_the_files_is_a_failed_step(self):
        self.include("local/\n")
        real = wt.git_result

        def fake(cwd, *args):
            return (128, "", "fatal: broken") if args[0] == "ls-files" else real(cwd, *args)

        with mock.patch.object(wt, "git_result", fake):
            code, out = self.in_process("create", REF, "--repo", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("FAILED the list of the files of .worktreeinclude: git ls-files failed: fatal: broken", out)
        self.assertTrue(self.is_listed(self.path()))

    def test_plan_gives_the_count_of_the_files_and_copies_nothing(self):
        out = self.script("create", REF, "--plan")
        self.assertNotIn(".worktreeinclude", out)
        self.include("local/\n")
        self.write("local/a.txt", "a\n")
        self.write("local/b.txt", "b\n")
        out = self.script("create", REF, "--plan")
        self.assertIn("STEP copy the files that .worktreeinclude names: 2", out.splitlines())
        self.assertFalse((self.repo / ".worktrees").exists())


class SeparateGitFolderTests(WorktreeCase):
    """A repository whose git folder has another name: .git is a file that names the folder."""

    def setUp(self):
        super().setUp()
        self.git_folder = self.repo / ".repo-git"
        run(["git", "init", "-q", f"--separate-git-dir={self.git_folder}"], cwd=self.repo, check=True)
        self.assertTrue((self.repo / ".git").is_file())
        with open(self.git_folder / "info" / "exclude", "a", encoding="utf-8") as out:
            out.write(".repo-git/\n")

    def test_git_lists_the_git_folder_as_the_first_worktree(self):
        # The reason for main_root(): without it, the script takes the git folder as the root.
        first = self.git("worktree", "list", "--porcelain").splitlines()[0]
        self.assertEqual(Path(first[len("worktree "):]).resolve(), self.git_folder.resolve())

    def test_create_puts_the_worktree_below_the_main_worktree(self):
        self.write(".claude/settings.local.json", SETTINGS)
        out = self.script("create", REF, "--base", "main")
        self.assertIn(f"REPO {self.repo}", out.splitlines())
        self.assertIn(f"MADE {self.path()}", out.splitlines())
        self.assertIn("SETTINGS copied .claude/settings.local.json", out)
        self.assertTrue(self.is_listed(self.path()))
        self.assertFalse((self.git_folder / ".worktrees").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_run_from_a_linked_worktree_uses_the_main_worktree(self):
        self.script("create", REF)
        out = self.script("create", "feature/second", cwd=self.path())
        self.assertIn(f"REPO {self.repo}", out.splitlines())
        self.assertIn(f"MADE {self.path('feature/second')}", out)
        (self.path() / "inner").mkdir()
        out = self.script("create", "feature/third", "--repo", self.path() / "inner")
        self.assertIn(f"MADE {self.path('feature/third')}", out)

    def test_remove_and_prune_use_the_main_worktree(self):
        self.script("create", REF)
        out = self.script("remove", REF, "--apply")
        self.assertIn(f"REMOVED {self.path()}", out)
        self.assertFalse(self.is_listed(self.path()))
        self.script("create", "feature/second")
        remove_tree(self.path("feature/second"))
        self.assertIn("RESULT: PRUNED.", self.script("prune", "--apply"))

    def test_add_exclude_writes_the_main_ignore_file(self):
        self.write(".gitignore", "Notes/\n")
        self.commit_all("no rule")
        self.git("push", "-q", "origin", "main")
        out = self.script("create", REF, "--add-exclude")
        self.assertIn("EXCLUDE added /.worktrees/", out)
        text = (self.repo / ".gitignore").read_text(encoding="utf-8")
        self.assertTrue(text.endswith("/.worktrees/\n"), text)
        self.assertEqual(self.git("status", "--porcelain").strip(), "M .gitignore")

    def test_file_of_the_git_folder_is_not_a_file_to_copy(self):
        self.write(".gitignore", ".worktrees/\nlocal/\n")
        self.write(".worktreeinclude", "config\n")
        self.commit_all("an include file whose pattern also matches the configuration file of git")
        self.git("push", "-q", "origin", "main")
        self.write("local/config", "mine\n")
        out = self.script("create", REF)
        self.assertEqual([line for line in out.splitlines() if line.startswith("INCLUDE ")],
                         ["INCLUDE copied local/config"])
        self.assertFalse((self.path() / ".repo-git").exists())

    def test_git_folder_outside_the_main_worktree(self):
        outside = self.tmp / "elsewhere.git"
        run(["git", "init", "-q", f"--separate-git-dir={outside}"], cwd=self.repo, check=True)
        out = self.script("create", REF)
        self.assertIn(f"MADE {self.path()}", out)
        out = self.script("create", "feature/second", cwd=self.path())
        self.assertIn(f"MADE {self.path('feature/second')}", out)

    def test_git_folder_with_the_name_dot_git_in_another_place(self):
        # Git then lists the folder above that git folder as the first worktree, and it is no worktree.
        store = self.tmp / "store" / "proj"
        store.mkdir(parents=True)
        run(["git", "init", "-q", f"--separate-git-dir={store / '.git'}"], cwd=self.repo, check=True)
        out = self.script("create", REF)
        self.assertIn(f"REPO {self.repo}", out.splitlines())
        self.assertIn(f"MADE {self.path()}", out)
        self.assertFalse((store / ".worktrees").exists())

    def test_run_from_the_git_folder_is_a_setup_error(self):
        result = run([sys.executable, "-I", SCRIPT, "prune", "--repo", self.git_folder])
        self.assertResult(result, 2, "separate git folder", "Give --repo <main worktree>")

    def test_linked_worktree_outside_the_main_worktree_is_a_setup_error(self):
        outside = self.tmp / "outside"
        self.git("worktree", "add", "-q", "-b", "feature/outside", outside)
        result = run([sys.executable, "-I", SCRIPT, "create", REF], cwd=outside)
        self.assertResult(result, 2, "separate git folder", "Give --repo <main worktree>")
        self.assertFalse(self.path().exists())
        out = self.script("create", REF, "--repo", self.repo, cwd=outside)
        self.assertIn(f"MADE {self.path()}", out)


if __name__ == "__main__":
    unittest.main()
