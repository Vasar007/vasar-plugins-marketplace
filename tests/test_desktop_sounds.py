"""Exercise the local installer on synthetic profiles. Never run a real player.

Never give a child process another profile variable such as LOCALAPPDATA or USERPROFILE. A Python launcher or an
installer below that child can then damage the real profile. Rewrite the paths in the copy of the package instead.
Start each child with no console window, and start Python only by the full path of its interpreter.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from support import REPO, load_module
from testkit import ScratchCase, clean_env, run

ROOT = REPO / "essentials" / "desktop-sounds"
SETUP = ROOT / "scripts" / "setup.py"
# A venv python.exe is a launcher, which setup.ps1 refuses.
PYTHON = getattr(sys, "_base_executable", sys.executable)
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
MANIFEST_KEYS = {".claude-plugin/plugin.json": {"name", "version", "description", "author", "repository", "keywords"},
                 ".codex-plugin/plugin.json": {"name", "version", "description", "skills"}}
CLIPS = ("stop.wav", "notification.wav", "session-start.wav", "prompt-submit.wav")
FILES = {
    ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "skills/.gitkeep",
    "assets/icon.png", "README.md", "scripts/setup.ps1", "scripts/setup.py",
    "scripts/desktop.ps1", "scripts/play.ps1", "scripts/player.ps1",
    "references/claude-code.md", "references/codex.md", "references/windows.md",
    "references/pack.example.json", "references/claude-code.json", "references/codex.json",
}


def inspect_package(root):
    paths = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    if paths != FILES:
        raise ValueError(paths ^ FILES)
    for name in paths - {"assets/icon.png"}:
        text = (root / name).read_text(encoding="utf-8")
        if "\0" in text or re.search(r"(?i)\b(curl|wget|invoke-webrequest|invoke-restmethod|"
                                     r"downloadfile|webclient|httpclient|urlopen|requests|urllib|iwr|irm|"
                                     r"start-bitstransfer|net\.sockets|socket|http\.client)\b", text):
            raise ValueError(name)
        if name in MANIFEST_KEYS and set(json.loads(text)) - MANIFEST_KEYS[name]:
            raise ValueError(name)


class PackageTests(ScratchCase):
    def test_inert_on_all_hosts(self):
        inspect_package(ROOT)
        copy = self.tmp / "copy"
        shutil.copytree(ROOT, copy)
        for name in ("clip.wav", ".voice.mp3", "extra.dat", "hooks/hooks.json"):
            file = copy / name
            file.parent.mkdir(exist_ok=True)
            file.write_bytes(b"RIFF\0")
            with self.assertRaises(ValueError):
                inspect_package(copy)
            file.unlink()
        manifest = copy / ".claude-plugin/plugin.json"
        original = manifest.read_bytes()
        write(manifest, dict(read(manifest), mcpServers={"x": {"command": "powershell.exe"}}))
        with self.assertRaises(ValueError):
            inspect_package(copy)
        manifest.write_bytes(original)
        inspect_package(copy)
        for data in (b"RIFF\0", b"Invoke-WebRequest https://example.invalid", b"iwr https://example.invalid"):
            (copy / "scripts/play.ps1").write_bytes(data)
            with self.assertRaises(ValueError):
                inspect_package(copy)

    @unittest.skipIf(os.name == "nt", "The Windows tests use an isolated copy of the desktop probe.")
    def test_no_linux_enrollment(self):
        result = run([sys.executable, "-I", "-B", SETUP, "claude", "enable"], cwd=self.tmp)
        self.assertResult(result, 1, "Windows desktop")
        self.assertEqual(list(self.tmp.iterdir()), [])


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def group(command):
    return {"hooks": [{"type": "command", "command": command, "async": True}]}


START = group("save-session --private")
LEGACY = group('powershell.exe -File "C:/old/sound-packs/play.ps1"')
BASE = {"hooks": {"SessionStart": [START]}, "extra": {"date": "2024-01-02T03:04:05Z"}}


class Profiles(ScratchCase):
    def setUp(self):
        super().setUp()
        # A Windows runner can give TEMP an 8.3 name. Setup stores the long pack path.
        self.tmp = self.tmp.resolve()
        self.package = shutil.copytree(ROOT, self.tmp / "cache")
        self.module = load_module("sounds", self.package / "scripts/setup.py")
        # The walk over project layers stops at the fixture home, so no test reads the real profile.
        self.work = self.tmp / "home" / "work"
        self.work.mkdir(parents=True)
        for name, value in (("cwd", self.work), ("home", self.tmp / "home")):
            folder = patch.object(Path, name, return_value=value)
            folder.start()
            self.addCleanup(folder.stop)
        system = patch.dict(os.environ, ProgramData=str(self.tmp / "system"))
        system.start()
        self.addCleanup(system.stop)
        self.local = self.tmp / "local data" / "desktop-sounds"
        self.profile = self.tmp / "claude" / "settings.json"
        self.codex = self.tmp / "codex" / "hooks.json"
        self.toml = self.codex.with_name("config.toml")
        self.pack = self.tmp / "Joe's žluťoučký"
        self.second = self.tmp / "second"
        for folder in (self.pack, self.second):
            folder.mkdir()
            for clip in CLIPS:
                (folder / clip).write_bytes(b"fixture")
        write(self.profile, BASE)
        write(self.codex, {"hooks": {"SessionStart": [START]}})
        self.toml.write_text('notify = ["preserve-me"]\n')
        self.original = self.toml.read_bytes()

    def control(self, *args, client="claude", identity="desktop"):
        options = self.module.arguments([client, *map(str, args)])
        profile = self.profile if client == "claude" else self.codex
        return self.module.configure(options, self.local, profile, identity)

    def enroll(self, *args, client="claude"):
        path = self.pack if client == "claude" else self.second
        self.control("enable", "--pack", path, "--reviewed", self.control(client=client)["review"],
                     *args, client=client)

    def test_preview_repeat_controls_refresh_and_removal(self):
        before = self.profile.read_bytes()
        preview = self.control()
        self.assertNotIn("private", str(preview))
        self.assertEqual(self.profile.read_bytes(), before)
        self.assertFalse(self.local.exists())
        self.enroll("--start", "--submit")
        self.enroll("--start", "--submit")
        self.enroll(client="codex")
        settings = read(self.profile)["hooks"]
        self.assertEqual(settings["SessionStart"][0], START)
        self.assertEqual(settings["SessionStart"][1]["matcher"], "startup")
        self.assertEqual(settings["Notification"][0]["matcher"], "permission_prompt")
        self.assertEqual(set(settings), {"Stop", "Notification", "SessionStart", "UserPromptSubmit"})
        self.assertEqual(len(settings["Stop"]), 1)
        self.assertEqual(len(settings["SessionStart"]), 2)
        codex = read(self.codex)["hooks"]
        self.assertEqual(set(codex), {"SessionStart", "Stop", "PermissionRequest"})
        for event in ("Stop", "PermissionRequest"):
            handler = codex[event][0]["hooks"][0]
            self.assertTrue(handler["async"])
            self.assertIn("command", handler)
            self.assertIn("play.ps1", handler["commandWindows"])
        enabled = self.profile.read_bytes()
        self.control("volume", "--level", "0.25")
        self.control("mute")
        status = self.control("status")
        self.assertTrue(status["muted"])
        self.assertEqual(status["volume"], 0.25)
        self.assertEqual(enabled, self.profile.read_bytes())
        self.control("unmute")
        with self.assertRaises(ValueError):
            self.control("select", "--pack", self.second)
        for level in ("nan", "inf", "1.5", "-0.1"):
            with self.assertRaises(ValueError):
                self.control("volume", "--level", level)
        self.assertEqual(self.control("status")["volume"], 0.25)
        self.upgrade()
        self.control("refresh", "--reviewed", self.control()["review"])
        self.assertIn("0.2.0", str(read(self.profile)["hooks"]["Stop"]))
        self.assertEqual(self.control("status")["volume"], 0.25)
        self.assertEqual(read(self.profile)["hooks"]["SessionStart"][0], START)
        self.control("remove")
        self.control("remove", client="codex")
        self.assertEqual(read(self.profile), BASE)
        self.assertEqual(read(self.codex), {"hooks": {"SessionStart": [START]}})
        self.assertEqual(self.toml.read_bytes(), self.original)
        self.assertEqual((self.pack / "stop.wav").read_bytes(), b"fixture")

    def upgrade(self, version="0.2.0"):
        manifest = self.package / ".claude-plugin/plugin.json"
        write(manifest, dict(read(manifest), version=version))

    def test_exact_migration_and_rollback(self):
        old = {"hooks": {"SessionStart": [LEGACY, START], "Notification": [LEGACY]}}
        write(self.profile, old)
        with self.assertRaises(ValueError):
            self.enroll()
        self.assertEqual(read(self.profile), old)
        self.enroll("--migrate")
        current = read(self.profile)["hooks"]
        self.assertNotIn("matcher", current["Notification"][0])
        self.assertNotIn("matcher", current["SessionStart"][-1])
        self.assertEqual(current["SessionStart"][0], START)
        self.control("remove", "--restore")
        self.assertEqual(read(self.profile), old)

    def test_refuse_conflicts_and_concurrent_edits(self):
        review = self.control()["review"]
        write(self.profile, {"hooks": {"Stop": [group("other")]}})
        with self.assertRaises(ValueError):
            self.control("enable", "--pack", self.pack, "--reviewed", review)
        for raw in ('{"hooks":null}', '{"hooks":{},"hooks":{}}', '{bad',
                    '{"hooks":{"Stop":[{"hooks":[{"command":"play-audio"}]}]}}'):
            self.profile.write_text(raw)
            with self.assertRaises(ValueError):
                self.enroll()
            self.assertEqual(self.profile.read_text(), raw)
        self.toml.write_text('[[hooks.Stop]]\n[[hooks.Stop.hooks]]\ntype="command"\ncommand="other"\n')
        with self.assertRaises(ValueError):
            self.enroll(client="codex")
        self.assertFalse(self.local.exists())

    def test_changed_handler_or_wrong_user_cannot_remove_another_command(self):
        self.enroll()
        with self.assertRaises(ValueError):
            self.control("remove", identity="another-pc")
        edited = read(self.profile)
        edited["hooks"]["Stop"] = [group("replacement")]
        write(self.profile, edited)
        self.assertIn("changed or missing sound hook: Stop", self.control()["conflicts"])
        for args in (("refresh", "--reviewed", "x"), ("remove", "--restore")):
            with self.assertRaises(ValueError):
                self.control(*args)
            self.assertEqual(read(self.profile), edited)
        self.assertEqual(self.control("remove"), {"result": "removed", "left": ["Stop"]})
        self.assertEqual(read(self.profile)["hooks"], {"SessionStart": [START], "Stop": [group("replacement")]})
        self.assertFalse((self.local / "claude.json").exists())

    def test_removal_without_any_sound_hook_and_duplicate_groups(self):
        self.enroll()
        doubled = read(self.profile)
        doubled["hooks"]["Stop"] *= 2
        write(self.profile, doubled)
        with self.assertRaisesRegex(ValueError, "duplicate.*Stop"):
            self.control("remove")
        self.assertEqual(read(self.profile), doubled)
        write(self.profile, BASE)
        before = self.profile.read_bytes()
        self.assertEqual(self.control("remove")["left"], ["Stop", "Notification"])
        self.assertEqual(self.profile.read_bytes(), before)
        self.enroll()
        self.assertEqual(len(read(self.profile)["hooks"]["Stop"]), 1)

    def test_new_event_flag_and_pack_with_missing_clips(self):
        (self.pack / "notification.wav").unlink()
        result = self.control("enable", "--pack", self.pack, "--reviewed", self.control()["review"])
        self.assertEqual(result["silent"], ["attention"])
        installed = self.profile.read_bytes()
        with self.assertRaisesRegex(ValueError, "run remove"):
            self.control("enable", "--start", "--reviewed", self.control()["review"])
        self.assertEqual(self.profile.read_bytes(), installed)
        (self.second / "pack.json").write_text('{"finish": "stop.wav", "attention": "../stop.wav"}')
        self.assertEqual(self.control("select", "--pack", self.second)["silent"], ["attention"])
        manifest = self.second / "pack.json"
        manifest.unlink()
        manifest.mkdir()
        self.assertEqual(self.control("select", "--pack", self.second)["silent"], ["attention", "finish"])

    def test_denied_metadata_marks_only_the_affected_actions_silent(self):
        routes = {"Stop": {"action": "finish"}, "Notification": {"action": "attention"}}
        # Older Python versions propagate permission errors from these path queries.
        with patch.object(Path, "exists", side_effect=PermissionError), \
                patch.object(Path, "read_bytes", side_effect=PermissionError):
            self.assertEqual(self.module.silent(self.pack, routes), ["attention", "finish"])

        def inspect_clip(path):
            if path.name == "notification.wav":
                raise PermissionError
            return path.name == "stop.wav"

        with patch.object(Path, "is_file", inspect_clip):
            self.assertEqual(self.module.silent(self.pack, routes), ["attention"])

    def test_refresh_takes_the_new_event_map_and_keeps_migrated_filters(self):
        write(self.profile, {"hooks": {"Notification": [LEGACY]}})
        self.enroll("--migrate", "--start")
        template = self.package / "references/claude-code.json"
        events = read(template)
        for version, matcher in (("0.2.0", "changed"), ("0.3.0", "changed-again")):
            with self.subTest(version=version):
                events["Notification"]["matcher"] = events["SessionStart"]["matcher"] = matcher
                write(template, events)
                self.upgrade(version)
                self.control("refresh", "--reviewed", self.control()["review"])
                hooks = read(self.profile)["hooks"]
                self.assertNotIn("matcher", hooks["Notification"][0])
                self.assertEqual(hooks["SessionStart"][0]["matcher"], matcher)

    def test_refresh_updates_defaults_even_if_the_old_filter_matched(self):
        old = dict(LEGACY, matcher="permission_prompt")
        write(self.profile, {"hooks": {"Notification": [old]}})
        self.enroll("--migrate", "--defaults")
        template = self.package / "references/claude-code.json"
        events = read(template)
        events["Notification"]["matcher"] = "changed"
        write(template, events)
        self.upgrade()
        self.control("refresh", "--reviewed", self.control()["review"])
        self.assertEqual(read(self.profile)["hooks"]["Notification"][0]["matcher"], "changed")

    def test_edit_during_setup_is_not_overwritten(self):
        review = self.control()["review"]
        stage = self.module.stage
        other = {"hooks": {"Stop": [group("other writer")]}}

        def edit(folder):
            stage(folder)
            write(self.profile, other)

        with patch.object(self.module, "stage", edit), self.assertRaisesRegex(ValueError, "changed"):
            self.control("enable", "--pack", self.pack, "--reviewed", review)
        self.assertEqual(read(self.profile), other)
        self.assertFalse((self.local / "claude.json").exists())
        self.assertFalse((self.local / "claude.pending").exists())

    def test_project_layers_stop_below_the_home_folder(self):
        sound = {"hooks": {"Stop": [group("play-audio")]}}
        write(self.tmp / "home/.claude/settings.json", sound)
        write(self.tmp / ".claude/settings.json", sound)
        self.assertEqual(self.control()["conflicts"], [])
        project = self.work / ".claude/settings.json"
        write(project, sound)
        self.assertEqual(self.control()["conflicts"], [str(project.resolve())])

    def test_codex_inline_hooks_conflict_but_trust_records_do_not(self):
        self.toml.write_text("[hooks.state.'C:\\src\\audio-tool\\.codex\\hooks.json:stop:0:0']\ntrusted_hash = 'y'\n")
        self.assertEqual(self.control(client="codex")["conflicts"], [])
        self.toml.write_text('[[hooks.PreToolUse]]\n[[hooks.PreToolUse.hooks]]\ntype="command"\ncommand="x"\n')
        self.assertEqual(self.control(client="codex")["conflicts"], [f"inline hooks in {self.toml}"])

    def test_pack_inside_the_local_folder_or_behind_a_short_name_is_refused(self):
        inside = self.local / "voices"
        shutil.copytree(self.pack, inside)
        with self.assertRaises(ValueError):
            self.control("enable", "--pack", inside, "--reviewed", self.control()["review"])
        if os.name != "nt":
            return
        import ctypes
        buffer = ctypes.create_unicode_buffer(1024)
        long = shutil.copytree(self.pack, self.package / "a long voice folder")
        self.assertTrue(ctypes.windll.kernel32.GetShortPathNameW(str(long), buffer, 1024))
        with self.assertRaises(ValueError):
            self.control("enable", "--pack", buffer.value, "--reviewed", self.control()["review"])

    def test_probes_open_no_window_and_use_the_stored_policy(self):
        done = subprocess.CompletedProcess([], 0, stdout=b"ready\r\n")
        env = {"SystemRoot": "C:/Windows", "PSExecutionPolicyPreference": "Bypass"}
        with patch.dict(os.environ, env), patch.object(self.module.subprocess, "run", return_value=done) as child:
            self.assertEqual(self.module.probe("player.ps1", "-Probe"), "ready")
        options = child.call_args.kwargs
        self.assertNotIn("PSEXECUTIONPOLICYPREFERENCE", {key.upper() for key in options["env"]})
        self.assertEqual(options["creationflags"], NO_WINDOW)
        failure = subprocess.CalledProcessError(1, "powershell.exe")
        with patch.dict(os.environ, env), patch.object(self.module.subprocess, "run", side_effect=failure):
            with self.assertRaisesRegex(ValueError, "execution policy"):
                self.module.probe("desktop.ps1")

    def test_interrupted_refresh_keeps_old_route(self):
        self.enroll()
        original = self.profile.read_bytes()
        self.upgrade()
        replace = os.replace

        def fail_profile(src, dst):
            if Path(dst) == self.profile:
                raise OSError("file busy")
            replace(src, dst)

        with patch.object(self.module.os, "replace", fail_profile), self.assertRaises(OSError):
            self.control("refresh", "--reviewed", self.control()["review"])
        self.assertEqual(self.profile.read_bytes(), original)
        self.assertEqual(self.control("status")["version"], "0.1.0")
        self.control("remove")
        self.assertEqual(read(self.profile), BASE)

    def test_interruption_after_profile_swap_recovers_on_retry(self):
        self.enroll()
        self.upgrade()
        replace = os.replace

        def stop_after_swap(src, dst):
            replace(src, dst)
            if Path(dst) == self.profile:
                raise KeyboardInterrupt

        with patch.object(self.module.os, "replace", stop_after_swap), self.assertRaises(KeyboardInterrupt):
            self.control("refresh", "--reviewed", self.control()["review"])
        write(self.profile, dict(read(self.profile), theme="dark"))
        self.assertEqual(self.control("status")["version"], "0.2.0")
        self.control("refresh", "--reviewed", self.control()["review"])
        self.assertEqual(len(read(self.profile)["hooks"]["Stop"]), 1)
        self.control("remove")
        self.assertEqual(read(self.profile), dict(BASE, theme="dark"))

    def test_recovery_stops_and_keeps_the_journal_on_a_mixed_profile(self):
        old = {"hooks": {"SessionStart": [LEGACY, START]}}
        write(self.profile, old)
        replace = os.replace

        def stop_after_swap(src, dst):
            replace(src, dst)
            if Path(dst) == self.profile:
                raise KeyboardInterrupt

        with patch.object(self.module.os, "replace", stop_after_swap), self.assertRaises(KeyboardInterrupt):
            self.enroll("--migrate")
        # The new hooks and the old group are both gone: nothing shows which state is right.
        write(self.profile, {"hooks": {"SessionStart": [START]}})
        for op in ("status", "remove"):
            with self.assertRaisesRegex(ValueError, "during recovery"):
                self.control(op)
        self.assertTrue((self.local / "claude.pending").exists())
        # The old group is back and no new hook is there, so the update did not happen.
        write(self.profile, dict(old, theme="dark"))
        self.enroll("--migrate")
        self.control("remove", "--restore")
        self.assertEqual(read(self.profile), dict(old, theme="dark"))

    def test_select_and_read_only_status(self):
        self.enroll()
        self.control("select", "--pack", self.second)
        before = {p: p.stat().st_mtime_ns for p in self.local.rglob("*")}
        self.assertEqual(self.control("status")["id"], "second")
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.local.rglob("*")})
        with self.assertRaises(ValueError):
            self.control("select", "--pack", self.package)
        self.assertEqual(self.control("status")["id"], "second")

    def test_duplicates_mixed_groups_and_changed_restore_lists_fail_closed(self):
        for groups in ([LEGACY, LEGACY], [{"hooks": LEGACY["hooks"] + START["hooks"]}]):
            data = {"hooks": {"Stop": groups}}
            write(self.profile, data)
            with self.assertRaises(ValueError):
                self.enroll("--migrate")
            self.assertEqual(read(self.profile), data)
        write(self.profile, {"hooks": {"SessionStart": [LEGACY, START]}})
        self.enroll("--migrate", "--defaults")
        installed = read(self.profile)
        installed["hooks"]["SessionStart"].append(group("new"))
        write(self.profile, installed)
        with self.assertRaises(ValueError):
            self.control("remove", "--restore")
        self.assertEqual(read(self.profile), installed)
        self.control("remove")
        self.assertEqual(read(self.profile)["hooks"]["SessionStart"], [START, group("new")])


@unittest.skipUnless(os.name == "nt", "Windows PowerShell and WPF run on the Windows job.")
class WindowsTests(ScratchCase):
    def setUp(self):
        super().setUp()
        # Windows PowerShell expands short paths in the script name.
        self.tmp = self.tmp.resolve()
        self.package = shutil.copytree(ROOT, self.tmp / "copy")
        # The names hold characters that cmd.exe and PowerShell treat as syntax outside quotes.
        self.local = self.tmp / "local & o'data"
        self.log = self.tmp / "calls"
        self.work = self.tmp / "home" / "work"
        self.work.mkdir(parents=True)
        self.env = clean_env(FIXTURE_LOCAL=str(self.local), FIXTURE_CLAUDE=str(self.tmp / "claude"),
                             FIXTURE_CODEX=str(self.tmp / "codex"), FIXTURE_SYSTEM=str(self.tmp / "system"),
                             FIXTURE_HOME=str(self.tmp / "home"), SOUND_LOG=str(self.log), TEST_HOST="fixture")
        self.rewrite("scripts/setup.py", {
            'os.environ["LOCALAPPDATA"]': ('os.environ["FIXTURE_LOCAL"]', 1),
            'os.getenv("CLAUDE_CONFIG_DIR",': ('os.getenv("FIXTURE_CLAUDE",', 1),
            'os.getenv("CODEX_HOME",': ('os.getenv("FIXTURE_CODEX",', 1),
            'os.getenv("ProgramData")': ('os.getenv("FIXTURE_SYSTEM")', 1),
            'os.environ["ProgramData"]': ('os.environ["FIXTURE_SYSTEM"]', 1),
            "Path.home()": ('Path(os.environ["FIXTURE_HOME"])', 3)})
        self.rewrite("scripts/play.ps1", {"$env:LOCALAPPDATA": ("$env:FIXTURE_LOCAL", 1)})
        self.shell = [os.environ["SystemRoot"] + r"\System32\WindowsPowerShell\v1.0\powershell.exe",
                      "-NoProfile", "-NonInteractive", "-File"]
        self.setup = self.shell + [self.package / "scripts/setup.ps1", PYTHON]
        (self.package / "scripts/desktop.ps1").write_text("if ($env:TEST_HOST) { $env:TEST_HOST }")
        (self.package / "scripts/player.ps1").write_text(
            "param($Path, $Volume, [switch]$Probe)\n"
            "if ($Probe) { 'ready'; return }\n"
            "if ($env:FAIL) { throw 'no device' }\n"
            "for ($i = 0; ; $i++) {\n"
            "  try { Add-Content -LiteralPath $env:SOUND_LOG -Encoding UTF8 -Value \"$Path|$Volume\"; break }\n"
            "  catch { if ($i -ge 50) { throw }; Start-Sleep -Milliseconds 40 }\n"
            "}\n")

    def rewrite(self, name, changes):
        """Point a script of the package copy at fixture variables. A new profile read must fail here."""
        path = self.package / name
        text = path.read_text(encoding="utf-8")
        for old, (new, count) in changes.items():
            self.assertEqual(text.count(old), count, old)
            text = text.replace(old, new)
        self.assertNotRegex(text, "(?i)LOCALAPPDATA|USERPROFILE|APPDATA")
        path.write_text(text, encoding="utf-8")

    def planted_modules(self):
        """A module path like the one of PowerShell 7, with modules that Windows PowerShell cannot load."""
        root = self.tmp / "ps7"
        for name in ("Microsoft.PowerShell.Management", "Microsoft.PowerShell.Utility"):
            manifest = root / name / (name + ".psd1")
            manifest.parent.mkdir(parents=True)
            manifest.write_text("@{ ModuleVersion = '99.0'; PowerShellVersion = '7.0'; CmdletsToExport = @("
                                "'Get-Content', 'Get-Item', 'Add-Type', 'ConvertFrom-Json', 'Test-Path') }")
        return str(root) + os.pathsep + os.environ.get("PSModulePath", "")

    def start(self, command, data, *, log=None):
        """Start a command with no window, send data, and return the running process."""
        env = dict(self.env, SOUND_LOG=str(log or self.log))
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   cwd=self.work, env=env, creationflags=NO_WINDOW)
        process.stdin.write(data)
        process.stdin.close()
        process.stdin = None
        return process

    def finish(self, *processes):
        try:
            for process in processes:
                out, err = process.communicate(timeout=30)
                self.assertEqual((process.returncode, out.strip(), err), (0, b"{}", b""))
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                process.wait()

    def calls(self, log=None):
        log = log or self.log
        return log.read_text(encoding="utf-8-sig").splitlines() if log.exists() else []

    def enable(self, client, *flags):
        pack = self.tmp / ("O'Brien Ž " + client)
        pack.mkdir()
        for clip in CLIPS:
            (pack / clip).write_bytes(b"fixture")
        preview = run(self.setup + [client], env=self.env, cwd=self.work)
        self.assertResult(preview, 0)
        self.assertFalse((self.local / "desktop-sounds" / (client + ".json")).exists())
        result = run(self.setup + [client, "enable", "--pack", pack, "--reviewed",
                                   json.loads(preview.stdout)["review"], *flags], env=self.env, cwd=self.work)
        self.assertResult(result, 0)
        return pack

    def event(self, client, name, **fields):
        data = json.dumps(dict(hook_event_name=name, prompt="private", **fields))
        folder = self.local / "desktop-sounds" / client / "0.1.0" / "scripts"
        result = run(self.shell + [folder / "play.ps1", client], stdin=data, env=self.env, timeout=15)
        self.assertResult(result, 0)
        self.assertEqual((result.stdout.strip(), result.stderr), ("{}", ""))

    def test_paired_stops_requests_and_silence(self):
        claude = self.enable("claude", "--start", "--submit")
        codex = self.enable("codex")
        shutil.rmtree(self.package)
        for turn in ("a", "b"):
            for client in ("claude", "codex"):
                self.event(client, "Stop", turn_id=turn, stop_hook_active=False)
        self.event("claude", "Notification", notification_type="permission_prompt")
        for i in range(2):
            self.event("codex", "PermissionRequest", turn_id="a", tool_use_id=str(i))
        self.event("claude", "SessionStart", source="startup")
        self.event("claude", "UserPromptSubmit")
        self.event("claude", "SessionStart", source="resume")
        self.event("claude", "Notification", notification_type="idle_prompt")
        self.event("claude", "Stop", stop_hook_active=True)
        self.event("claude", "SubagentStop")
        self.event("claude", "Stop", agent_id="agent-1")
        self.event("claude", "UserPromptSubmit", agent_id="agent-1")
        self.event("claude", "Stop", interrupted=True)
        self.event("claude", "Notification", notification_type="permission_prompt", agent_id="agent-1")
        self.event("codex", "PermissionRequest", turn_id="a", agent_id="agent-1", agent_type="worker")
        state = self.local / "desktop-sounds/claude.json"
        current = state.read_bytes()
        write(state, dict(read(state), version="0.0.9"))
        self.event("claude", "Stop")
        state.write_bytes(current)
        self.event("codex", "Interrupt")
        self.event("codex", "SessionStart", source="startup")
        self.env["TEST_HOST"] = "wrong"
        self.event("claude", "Stop")
        self.env["TEST_HOST"] = "fixture"
        self.env["FAIL"] = "device"
        self.event("claude", "Stop")
        del self.env["FAIL"]
        (claude / "stop.wav").unlink()
        self.event("claude", "Stop")
        write(claude / "pack.json", {"finish": "../stop.wav"})
        (self.tmp / "stop.wav").write_bytes(b"fixture")
        self.event("claude", "Stop")
        (self.local / "desktop-sounds/codex/0.1.0/scripts/player.ps1").unlink()
        self.event("codex", "Stop")
        calls = self.log.read_text(encoding="utf-8-sig").splitlines()
        expected = [claude / "stop.wav", codex / "stop.wav"] * 2 + [
            claude / "notification.wav", codex / "notification.wav", codex / "notification.wav",
            claude / "session-start.wav", claude / "prompt-submit.wav",
            claude / "notification.wav", codex / "notification.wav"]
        self.assertEqual(calls, [str(path) + "|0.5" for path in expected])

    def test_real_host_gate_and_missing_player(self):
        self.env["WSL_INTEROP"] = "mock"
        for command in (self.setup, [PYTHON, "-I", "-B", self.package / "scripts/setup.py"]):
            result = run(command + ["claude", "enable"], cwd=self.work, env=self.env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Use an interactive Windows desktop", result.stdout + result.stderr)
        del self.env["WSL_INTEROP"]
        (self.package / "scripts/player.ps1").unlink()
        result = run(self.setup + ["claude", "enable"], cwd=self.work, env=self.env)
        self.assertResult(result, 1, "A Windows probe failed")
        self.assertFalse(self.local.exists())
        self.assertFalse((self.tmp / "claude").exists())

    def test_only_a_local_interactive_workstation_gets_an_identity(self):
        # A fake desktop that passes. Each case then changes one fact, so each rule has a case that needs it.
        harness = self.tmp / "probe.ps1"
        harness.write_text(
            "param($Probe)\n"
            "function Get-ItemProperty { param($Path)\n"
            "  if ($Path -like '*ProductOptions') { return [pscustomobject]@{ProductType=$env:FAKE_PRODUCT} }\n"
            "  [pscustomobject]@{MachineGuid='fake-machine'}\n}\n"
            "function Get-Process { if ($env:FAKE_EXPLORER) {\n"
            "  [pscustomobject]@{SessionId=[Diagnostics.Process]::GetCurrentProcess().SessionId} } }\n"
            "function Get-CimInstance {\n"
            "  [pscustomobject]@{Name=$env:FAKE_ANCESTOR; ParentProcessId=0; CreationDate=[datetime]'2000-01-01'} }\n"
            "if (![Environment]::UserInteractive -or ![Diagnostics.Process]::GetCurrentProcess().SessionId) {\n"
            "  'no session'; return }\n"
            "& $Probe\n"
            "$null = ConvertFrom-Json '{}'\n")
        desktop = clean_env(drop=("WSL_INTEROP", "WSL_DISTRO_NAME", "SSH_CONNECTION", "SSH_CLIENT", "SESSIONNAME"),
                            FAKE_PRODUCT="WinNT", FAKE_EXPLORER="1", FAKE_ANCESTOR="explorer.exe",
                            PSMODULEPATH=self.planted_modules())

        def identity(**facts):
            result = run(self.shell + [harness, ROOT / "scripts/desktop.ps1"], cwd=self.work,
                         env=dict(desktop, **facts))
            self.assertResult(result, 0)
            self.assertEqual(result.stderr, "")
            return result.stdout.strip()

        control = identity()
        if control == "no session":
            self.skipTest("This process has no interactive session, so no desktop control exists.")
        self.assertRegex(control, r"^fake-machine/S-1-")
        for name, value in (("FAKE_PRODUCT", "ServerNT"), ("FAKE_EXPLORER", ""), ("FAKE_ANCESTOR", "wslhost.exe"),
                            ("FAKE_ANCESTOR", "sshd.exe"), ("WSL_INTEROP", "1"), ("WSL_DISTRO_NAME", "x"),
                            ("SSH_CONNECTION", "1"), ("SSH_CLIENT", "1"), ("SESSIONNAME", "RDP-Tcp#1")):
            with self.subTest(name=name, value=value):
                self.assertEqual(identity(**{name: value}), "")

    def test_setup_refuses_a_launcher_or_an_alias(self):
        fake = self.tmp / "fake.ps1"
        fake.write_text("'interpreter started'")
        harness = self.tmp / "guard.ps1"
        harness.write_text(
            "param($Setup, $Fake)\n"
            "function Get-Item {\n"
            "  [pscustomobject]@{VersionInfo=[pscustomobject]@{ProductName=$env:FAKE_PRODUCT\n"
            "    InternalName=$env:FAKE_INTERNAL}} }\n"
            "& $Setup $Fake claude\n")

        def guard(product, internal):
            env = dict(self.env, FAKE_PRODUCT=product, FAKE_INTERNAL=internal)
            return run(self.shell + [harness, self.package / "scripts/setup.ps1", fake], cwd=self.work, env=env)

        for product, internal in (("Python", "Python Launcher"), ("manage", "manage"), ("", "")):
            with self.subTest(product=product, internal=internal):
                result = guard(product, internal)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("interpreter started", result.stdout)
        self.assertResult(guard("Python", "Python Console"), 0, "interpreter started")

    def test_powershell_7_module_path_keeps_the_sound(self):
        pack = self.enable("claude")
        self.env["PSMODULEPATH"] = self.planted_modules()
        self.event("claude", "Stop")
        self.assertEqual(self.calls(), [str(pack / "stop.wav") + "|0.5"])

    def test_short_local_path_still_finds_the_active_player(self):
        import ctypes
        pack = self.enable("claude")
        buffer = ctypes.create_unicode_buffer(1024)
        self.assertTrue(ctypes.windll.kernel32.GetShortPathNameW(str(self.local), buffer, 1024))
        if buffer.value == str(self.local):
            self.skipTest("The volume does not provide a short name.")
        self.env["FIXTURE_LOCAL"] = buffer.value
        self.event("claude", "Stop")
        self.assertEqual(self.calls(), [str(pack / "stop.wav") + "|0.5"])

    def test_utf_8_event_on_a_double_byte_console(self):
        pack = self.enable("claude")
        script = self.local / "desktop-sounds/claude/0.1.0/scripts/play.ps1"
        data = json.dumps({"hook_event_name": "Stop", "last_assistant_message": "\u306f\u3044\""},
                          ensure_ascii=False).encode("utf-8")
        # chcp changes only the hidden console of this child.
        line = f'chcp 932 >nul && "{self.shell[0]}" -NoProfile -NonInteractive -File "{script}" claude'
        self.finish(self.start(f'{os.environ["ComSpec"]} /C "{line}"', data))
        self.assertEqual(self.calls(), [str(pack / "stop.wav") + "|0.5"])

    def test_stalled_player_closes_without_an_audio_device(self):
        # Exercise the actual WPF dispatcher and timer. Only the media object is a stub.
        original = (ROOT / "scripts/player.ps1").read_text(encoding="utf-8")
        constructor = "[Windows.Media.MediaPlayer]::new()"
        self.assertEqual(original.count(constructor), 1)
        stub = """
class SilentPlayer {
    [double] $Volume
    [void] add_MediaEnded([scriptblock] $callback) {}
    [void] add_MediaFailed([scriptblock] $callback) {}
    [void] Open([Uri] $source) {}
    [void] Play() { [Console]::WriteLine('started') }
    [void] Close() { [Console]::WriteLine('closed') }
}
"""
        source = original.replace(constructor, "[SilentPlayer]::new()").replace(
            "Add-Type -AssemblyName PresentationCore", stub + "\nAdd-Type -AssemblyName PresentationCore")
        player = self.tmp / "silent.ps1"
        player.write_text(source)
        self.env["PSMODULEPATH"] = self.planted_modules()
        # The player stops after 5 seconds. The rest of the time is for the start of PowerShell and WPF on a busy CI runner.
        result = run(self.shell + [player, "-Path", self.tmp / "dummy.wav", "-Volume", "0.5"],
                     cwd=self.tmp, env=self.env, timeout=60)
        self.assertResult(result, 0)
        self.assertEqual(result.stdout.splitlines(), ["started", "closed"])

    def test_simultaneous_commands_and_private_controls_after_cache_loss(self):
        first = self.enable("claude")
        second = self.enable("codex")
        claude = read(self.tmp / "claude/settings.json")["hooks"]["Stop"][0]["hooks"][0]
        codex = read(self.tmp / "codex/hooks.json")["hooks"]["Stop"][0]["hooks"][0]
        self.assertTrue(claude["async"] and codex["async"])
        self.assertEqual(claude["command"].split("\\")[-1], "powershell.exe")
        # Codex runs the line through cmd.exe, so the test does the same.
        claude_command = [claude["command"], *claude["args"]]
        codex_command = f'{os.environ["ComSpec"]} /C "{codex["commandWindows"]}"'
        codex_log = self.tmp / "codex-calls"
        shutil.rmtree(self.package)
        scripts = self.local / "desktop-sounds/claude/0.1.0/scripts"

        def control(*args):
            result = run(self.shell + [scripts / "setup.ps1", PYTHON, "claude", *args],
                         cwd=self.work, env=self.env)
            self.assertResult(result, 0)

        control("volume", "--level", "0.25")
        control("mute")
        self.event("claude", "Stop")
        control("unmute")
        self.assertFalse(self.log.exists())
        event = b'{"hook_event_name":"Stop","stop_hook_active":false}'
        self.finish(self.start(claude_command, event), self.start(codex_command, event, log=codex_log))
        claude_calls = [str(first / "stop.wav") + "|0.25"]
        self.assertEqual(self.calls(), claude_calls)
        self.assertEqual(self.calls(codex_log), [str(second / "stop.wav") + "|0.5"])
        control("volume", "--level", "0")
        self.event("claude", "Stop")
        self.assertEqual(self.calls(), claude_calls)
        control("remove")
        self.assertEqual(read(self.tmp / "claude/settings.json"), {})
        self.assertTrue((first / "stop.wav").exists())


if __name__ == "__main__":
    unittest.main()
