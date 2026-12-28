"""Tests for the Codex bridge. Use disposable scripts, never the user's clone."""
import json
import os
import re
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from support import REPO
from testkit import ScratchCase, clean_env, git_init, load_module, run

PLUGIN = REPO / "knowledge/kb"
BRIDGE = PLUGIN / "scripts/codex_hook.py"
HOOKS = json.loads((PLUGIN / "hooks/codex-hooks.json").read_text(encoding="utf-8"))["hooks"]


class CodexNotes(ScratchCase):
    def setUp(self):
        super().setUp()
        # Windows runners can supply an 8.3 alias for TEMP. The guard returns the full path.
        clone = git_init(self.tmp / "notes with spaces")
        self.root = clone.resolve()
        self.hooks = self.root / "_agents/hooks"
        self.hooks.mkdir(parents=True)
        (self.root / "_agents/RULES.md").touch()
        self.log = self.tmp / "events"
        for name in ("guard", "check-note", "session-end"):
            (self.hooks / (name + ".sh")).write_bytes(b"""#!/bin/bash
input=$(cat)
echo "$input" >> "$EVENT_LOG"
case "$input" in *refuse.md*) echo "Refused by $0" >&2; exit 2 ;; esac
""")
        (self.hooks / "guard_checks.py").write_text(
            "import json, os, sys\n"
            "data = json.load(sys.stdin)\n"
            "data['args'] = sys.argv[1:]\n"
            "with open(os.environ['EVENT_LOG'], 'a', encoding='utf8') as f: print(json.dumps(data), file=f)\n"
            "sys.exit(2 if 'git add' in data['tool_input']['command'] else 0)\n", encoding="utf-8")
        self.env = clean_env(("KB_EXTRA_ROOT",), KB_DIR=str(clone), EVENT_LOG=str(self.log))

    def call(self, body="", event="PreToolUse", tool="apply_patch", **extra):
        data = dict(hook_event_name=event, session_id="abc-123", cwd=str(self.root), tool_name=tool,
                    tool_input={"command": body}, transcript_path=str(self.tmp / "session"))
        data.update(extra)
        return run([sys.executable, "-I", "-B", BRIDGE], stdin=json.dumps(data), cwd=self.root, env=self.env)

    def patch(self, body, **kwargs):
        return self.call("*** Begin Patch\n" + body + "\n*** End Patch", **kwargs)

    def events(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def denied(self, result):
        self.assertResult(result, 0)
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(output["permissionDecision"], "deny")
        return output["permissionDecisionReason"]

    def test_move_checks_source_and_destination_and_later_denial_blocks_the_whole_patch(self):
        result = self.patch("*** Update File: old.md\n*** Move to: new.md\n@@\n-a\n+b\n"
                            "*** Add File: folder/../refuse.md\n+test")
        self.assertIn("Refused", self.denied(result))
        files = [Path(row["tool_input"]["file_path"]) for row in self.events()]
        self.assertEqual(files, [self.root / name for name in ("old.md", "new.md", "refuse.md")])

    def test_owner_rows_and_whole_file_replacement(self):
        (self.root / "owner-decisions.md").write_text("| old |\n", encoding="utf-8")
        for patch in ("*** Delete File: owner-decisions.md", "*** Add File: owner-decisions.md\n+new",
                      "*** Update File: owner-decisions.md\n@@\n-| old |\n+| new |",
                      "*** Update File: owner-decisions.md\n*** Move to: other.md\n@@\n-| old |\n+| new |",
                      " *** Delete File: owner-decisions.md\n*** Add File: ok.md\n+x",
                      "*** Update File: new.md\n*** Move to: owner-decisions.md\n@@\n-a\n+b"):
            with self.subTest(patch=patch):
                self.denied(self.patch(patch))
        result = self.patch("*** Update File: owner-decisions.md\n@@\n | old |\n+| new |")
        self.assertResult(result, 0)
        self.assertEqual(result.stdout, "")

    def test_new_owner_file_gets_a_note_check_after_creation(self):
        body = "*** Add File: owner-decisions.md\n+| new |"
        self.assertEqual(self.patch(body).stdout, "")
        (self.root / "owner-decisions.md").write_text("| new |\n", encoding="utf-8")
        self.assertResult(self.patch(body, event="PostToolUse"), 0)
        self.assertEqual(len(self.events()), 2)

    def test_markdown_divider_in_patch_context_is_not_a_file_header(self):
        result = self.patch("*** Update File: a.md\n@@\n ***\n+new")
        self.assertResult(result, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(self.events()), 1)

    def test_post_checks_existing_notes_even_after_an_earlier_error(self):
        for name in ("refuse.md", "ok.md", "skip.txt"):
            (self.root / name).touch()
        result = self.patch("*** Delete File: gone.md\n*** Add File: refuse.md\n+1\n"
                            "*** Add File: ok.md\n+2\n*** Add File: skip.txt\n+3", event="PostToolUse")
        self.assertResult(result, 2, "Refused")
        paths = [Path(row["tool_input"]["file_path"]).name for row in self.events()]
        self.assertEqual(paths, ["refuse.md", "ok.md"])

    def test_shell_guard_never_grants_permission(self):
        self.denied(self.call("git add notes.md", tool="Bash"))
        result = self.call("git status", tool="Bash")
        self.assertResult(result, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.events()[0]["args"], ["git", self.root.as_posix(), "--shell",
                                                    "powershell" if os.name == "nt" else "bash"])

    def test_a_retired_layout_cannot_authorize_an_edit(self):
        (self.root / "_agents").rename(self.root / "_claude")
        self.assertIn("KB_DIR", self.denied(self.patch("*** Add File: ok.md\n+x")))
        self.assertFalse(self.log.exists())

    def test_bad_input_and_missing_guard_cannot_silently_allow_edits(self):
        self.denied(self.patch("*** Add File: ok.md\n+x\n *** Add File: _private/z.md\n+y"))
        self.denied(self.call("unrecognized"))
        self.denied(self.patch("*** Rename File: a.md"))
        (self.hooks / "guard.sh").unlink()
        self.denied(self.patch("*** Add File: a.md\n+test"))

    def test_case_sensitive_bash_rule_and_tool_workdir(self):
        (self.hooks / "guard.sh").write_bytes(b"""#!/bin/bash
input=$(cat)
case "$input" in *"/_projects/KB/tools/kb-fts/"*) echo blocked >&2; exit 2 ;; esac
""")
        name = "_projects/KB/tools/kb-fts/x.py"
        if os.name == "nt":
            name = name.swapcase()
        command = f"*** Begin Patch\n*** Add File: {name}\n+test\n*** End Patch"
        result = self.call(cwd=str(self.tmp), tool_input={"command": command, "workdir": self.root.name})
        self.assertIn("blocked", self.denied(result))

    def test_session_cleanup_gets_only_the_session_id(self):
        self.assertResult(self.call(event="SessionEnd"), 0)
        self.assertEqual(self.events(), [{"session_id": "abc-123"}])

    def test_no_project_hook_discovery(self):
        self.env.pop("KB_DIR")
        self.env.update(HOME=str(self.tmp), USERPROFILE=str(self.tmp))
        result = self.patch("*** Add File: refuse.md\n+a")
        self.assertResult(result, 0)
        self.assertEqual(result.stdout, "")
        self.assertFalse(self.log.exists())

    def test_start_context_and_unlock(self):
        for event in ("SessionStart", "SubagentStart"):
            output = json.loads(self.call(event=event).stdout)["hookSpecificOutput"]
            self.assertIn(self.root.as_posix(), output["additionalContext"])
            msg = self.call(event=event, transcript_path="kb-unlock/session").stdout
            self.assertNotIn(self.root.as_posix(), msg)
            self.assertIn("Unlock", msg)

    def test_unlock_starts_before_any_root_lookup(self):
        self.env["KB_DIR"] = "invalid"
        for event in ("SessionStart", "SubagentStart"):
            for path in ({"cwd": str(self.tmp / "KB-Unlock")}, {"transcript_path": "kb-unlock/session"}):
                result = self.call(event=event, **path)
                self.assertResult(result, 0)
                self.assertIn("Unlock", json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"])

    def test_old_start_script_never_runs(self):
        baseline = self.call(event="SessionStart")
        self.assertResult(baseline, 0)
        (self.hooks / "session-start.sh").write_bytes(b'# KB_CODEX_START_V10\necho sync > "$EVENT_LOG"\n')
        self.assertEqual(self.call(event="SessionStart").stdout, baseline.stdout)
        self.assertFalse(self.log.exists())

    def test_only_session_start_adds_shared_warnings(self):
        project = self.tmp / "project with spaces"
        project.mkdir()
        self.env.update(KB_GARDENER="1", GIT_DIR="unrelated", KB_EXTRA_ROOT="wrong")
        (self.hooks / "session-start.sh").write_bytes(b"""# KB_CODEX_START_V1
cat > "$EVENT_LOG"
[[ $# = 1 && $1 = --codex && $KB_DIR = "$KB_EXTRA_ROOT" ]] || exit 1
[[ -z $KB_GARDENER && -z $GIT_DIR && -d "$KB_DIR/_agents" && -e ./local ]] || exit 1
echo "Review the report."
""")
        (project / "local").touch()
        for fields in ({"event": "SubagentStart"}, {"event": "SessionStart", "transcript_path": "kb-unlock/x"}):
            self.assertNotIn("Review the report.", self.call(**fields).stdout)
            self.assertFalse(self.log.exists())
        result = self.call(event="SessionStart", cwd=str(project), body="private")
        self.assertResult(result, 0)
        output = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(self.root.as_posix(), output)
        self.assertIn("Review the report.", output)
        self.assertEqual(self.events(), [{"cwd": project.as_posix(), "transcript_path": str(self.tmp / "session")}])

    def test_failed_start_keeps_the_root_and_omits_diagnostics(self):
        (self.hooks / "session-start.sh").write_bytes(
            b"# KB_CODEX_START_V1\necho private\necho private >&2\nexit 1\n")
        result = self.call(event="SessionStart")
        self.assertResult(result, 0)
        self.assertNotIn("private", result.stdout + result.stderr)
        msg = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(self.root.as_posix(), msg)
        self.assertIn("warnings unavailable", msg)

    def hang(self, name):
        """Write a hook script with a child that no longer has its parent and creates a file after the limit."""
        late = self.tmp / "late"
        child = f"import time, pathlib; time.sleep(9); pathlib.Path({late.as_posix()!r}).touch()"
        (self.hooks / f"{name}.sh").write_bytes(
            f"""# KB_CODEX_START_V1
("{Path(sys.executable).as_posix()}" -c "{child}" &)
sleep 30
""".encode())
        return late

    def test_the_limit_ends_a_hanging_script_and_its_children(self):
        late = self.hang("session-end")
        self.hang("session-start")
        begin = time.monotonic()
        with ThreadPoolExecutor() as pool:
            end = pool.submit(self.call, event="SessionEnd")
            start = pool.submit(self.call, event="SessionStart")
            self.assertResult(end.result(), 2, "timed out")
            ended = time.monotonic() - begin
            message = json.loads(start.result().stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("warnings unavailable", message)
        # The scripts hang for 30 seconds. The margin is for a slow runner.
        self.assertLess(ended, 8)
        self.assertLess(time.monotonic() - begin, 15)
        time.sleep(max(0, begin + 12 - time.monotonic()))
        self.assertFalse(late.exists(), "a child of the script outlived the limit")

    def test_a_guard_that_times_out_blocks_the_edit(self):
        self.hang("guard")
        bridge = load_module("codex_hook", BRIDGE)
        begin = time.monotonic()
        with self.assertRaisesRegex(bridge.Blocked, "guard timed out"):
            bridge.run_guard(self.root, "guard", {}, self.root, begin + 1)
        self.assertLess(time.monotonic() - begin, 8)

    def blocked_as_a_note(self, path, **kwargs):
        """The bridge refuses the path itself, or the guard gets the plain path of the note."""
        self.log.write_bytes(b"")
        reason = self.denied(self.patch(f"*** Add File: {path}\n+x", **kwargs))
        if "device path" not in reason and "Ambiguous" not in reason:
            self.assertEqual([row["tool_input"]["file_path"] for row in self.events()],
                             [(self.root / "refuse.md").as_posix()])

    @unittest.skipUnless(os.name == "nt", "device paths exist only on Windows")
    def test_a_device_path_cannot_skip_the_guard(self):
        note = str(self.root / "refuse.md")
        slashed = note.replace("\\", "/")
        share = note.replace(":", "$", 1)
        for path in ("\\\\?\\" + note, "//?/" + slashed, "\\\\.\\" + note, "//./" + slashed, "/\\?/" + slashed,
                     "\\\\?\\UNC\\localhost\\" + share, "//?/UNC/localhost/" + share.replace("\\", "/"),
                     "\\\\?\\GLOBALROOT\\DosDevices\\" + note, "\\??\\" + note):
            with self.subTest(path=path):
                self.blocked_as_a_note(path)

    @unittest.skipUnless(os.name == "nt", "device paths exist only on Windows")
    def test_a_long_form_of_the_root_or_the_working_directory_keeps_the_guard(self):
        long = "\\\\?\\" + str(self.root)
        (self.root / "owner-decisions.md").touch()
        delete = "*** Delete File: owner-decisions.md"
        self.assertIn("owner decisions", self.denied(self.patch(delete, cwd=long)))
        self.env["KB_DIR"] = long
        self.assertIn("owner decisions", self.denied(self.patch(delete)))

    @unittest.skipUnless(os.name == "nt", "only Windows opens a console window")
    def test_a_script_opens_no_console_window(self):
        bridge = load_module("codex_hook", BRIDGE)
        with patch.object(subprocess, "Popen", side_effect=OSError) as launch, self.assertRaises(OSError):
            bridge.run_guard(self.root, "guard", {}, self.root)
        self.assertEqual(launch.call_args.kwargs["creationflags"], subprocess.CREATE_NO_WINDOW)

    def test_manifest_matches_only_the_intended_tools(self):
        for event, expected in (("PreToolUse", ["apply_patch", "Bash"]), ("PostToolUse", ["apply_patch"])):
            matches = [tool for tool in ("apply_patch", "Bash", "BashOther", "mcp__test__write")
                       if any(re.search(group["matcher"], tool) for group in HOOKS[event])]
            self.assertEqual(matches, expected)
            self.assertFalse(any(h.get("async") for group in HOOKS[event] for h in group["hooks"]))
