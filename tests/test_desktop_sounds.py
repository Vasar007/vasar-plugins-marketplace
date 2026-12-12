"""Exercise the local installer on synthetic profiles. Never run a real player."""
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
from testkit import ScratchCase, run

ROOT = REPO / "essentials" / "desktop-sounds"
SETUP = ROOT / "scripts" / "setup.py"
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
                                     r"downloadfile|webclient|httpclient|urlopen|requests|urllib)\b", text):
            raise ValueError(name)
        if name.endswith("/plugin.json") and "hooks" in json.loads(text):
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
        for data in (b"RIFF\0", b"Invoke-WebRequest https://example.invalid"):
            (copy / "scripts/play.ps1").write_bytes(data)
            with self.assertRaises(ValueError):
                inspect_package(copy)

    @unittest.skipIf(os.name == "nt", "The Windows tests use an isolated copy of the desktop probe.")
    def test_no_linux_or_wsl_enrollment_even_with_a_shell(self):
        stub = self.tmp / "powershell.exe"
        stub.write_text("#!/bin/sh\ntouch started\n")
        stub.chmod(0o755)
        for wsl in ("Ubuntu", ""):
            env = dict(os.environ, HOME=str(self.tmp), LOCALAPPDATA=str(self.tmp),
                       WSL_DISTRO_NAME=wsl, PATH=str(self.tmp) + os.pathsep + os.environ["PATH"])
            result = run([sys.executable, "-I", "-B", SETUP, "claude", "enable"],
                         cwd=self.tmp, env=env)
            self.assertResult(result, 1, "Windows desktop")
            self.assertEqual(list(self.tmp.iterdir()), [stub])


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
        self.package = shutil.copytree(ROOT, self.tmp / "cache")
        self.module = load_module("sounds", self.package / "scripts/setup.py")
        cwd = patch.object(Path, "cwd", return_value=self.tmp)
        cwd.start()
        self.addCleanup(cwd.stop)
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
            for clip in ("stop.wav", "notification.wav", "session-start.wav", "prompt-submit.wav"):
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

    def upgrade(self):
        manifest = self.package / ".claude-plugin/plugin.json"
        write(manifest, dict(read(manifest), version="0.2.0"))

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
        with self.assertRaises(ValueError):
            self.control("remove")
        self.assertEqual(read(self.profile), edited)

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
        self.control("refresh", "--reviewed", self.control()["review"])
        self.assertEqual(len(read(self.profile)["hooks"]["Stop"]), 1)
        self.control("remove")
        self.assertEqual(read(self.profile), BASE)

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
        self.package = shutil.copytree(ROOT, self.tmp / "copy")
        self.local = self.tmp / "local data"
        self.log = self.tmp / "calls"
        self.env = dict(os.environ, LOCALAPPDATA=str(self.local), CLAUDE_CONFIG_DIR=str(self.tmp / "claude"),
                        CODEX_HOME=str(self.tmp / "codex"), SOUND_LOG=str(self.log), TEST_HOST="fixture",
                        PROGRAMDATA=str(self.tmp / "system"))
        self.shell = [os.environ["SystemRoot"] + r"\System32\WindowsPowerShell\v1.0\powershell.exe",
                      "-NoProfile", "-NonInteractive", "-File"]
        self.setup = self.shell + [self.package / "scripts/setup.ps1", sys.executable]
        (self.package / "scripts/desktop.ps1").write_text("if ($env:TEST_HOST) { $env:TEST_HOST }")
        (self.package / "scripts/player.ps1").write_text(
            "param($Path, $Volume, [switch]$Probe)\n"
            "if ($Probe) { 'ready'; return }\n"
            "if ($env:FAIL) { throw 'no device' }\n"
            "Add-Content -LiteralPath $env:SOUND_LOG -Encoding UTF8 -Value \"$Path|$Volume\"\n")

    def enable(self, client, *flags):
        pack = self.tmp / ("O'Brien Ž " + client)
        pack.mkdir()
        for clip in ("stop.wav", "notification.wav", "session-start.wav", "prompt-submit.wav"):
            (pack / clip).write_bytes(b"fixture")
        preview = run(self.setup + [client], env=self.env, cwd=self.tmp)
        self.assertResult(preview, 0)
        self.assertFalse((self.local / "desktop-sounds" / (client + ".json")).exists())
        result = run(self.setup + [client, "enable", "--pack", pack, "--reviewed",
                                   json.loads(preview.stdout)["review"], *flags], env=self.env, cwd=self.tmp)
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
            claude / "session-start.wav", claude / "prompt-submit.wav"]
        self.assertEqual(calls, [str(path) + "|0.5" for path in expected])

    def test_real_host_gate_and_missing_player(self):
        self.env["WSL_INTEROP"] = "mock"
        result = run(self.setup + ["claude", "enable"], cwd=self.tmp, env=self.env)
        self.assertNotEqual(result.returncode, 0)
        del self.env["WSL_INTEROP"]
        (self.package / "scripts/player.ps1").unlink()
        result = run(self.setup + ["claude", "enable"], cwd=self.tmp, env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.local.exists())
        self.assertFalse((self.tmp / "claude").exists())

    def test_server_and_interop_do_not_return_an_identity(self):
        harness = self.tmp / "probe.ps1"
        harness.write_text(
            "param($Probe)\n"
            "function Get-ItemProperty { param($Path)\n"
            "  if ($Path -like '*ProductOptions') { [pscustomobject]@{ProductType='ServerNT'}; return }\n"
            "  throw 'unexpected identity read'\n}\n"
            "& $Probe\n")
        for environment in ({"WSL_INTEROP": "1"}, {"SSH_CONNECTION": "1"}, {}):
            result = run(self.shell + [harness, ROOT / "scripts/desktop.ps1"], cwd=self.tmp,
                         env=dict(self.env, **environment))
            self.assertResult(result, 0)
            self.assertEqual(result.stdout + result.stderr, "")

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
        result = run(self.shell + [player, "-Path", self.tmp / "dummy.wav", "-Volume", "0.5"],
                     cwd=self.tmp, env=self.env, timeout=12)
        self.assertResult(result, 0)
        self.assertEqual(result.stdout.splitlines(), ["started", "closed"])

    def test_simultaneous_commands_and_private_controls_after_cache_loss(self):
        first = self.enable("claude")
        second = self.enable("codex")
        claude = read(self.tmp / "claude/settings.json")["hooks"]["Stop"][0]["hooks"][0]
        codex = read(self.tmp / "codex/hooks.json")["hooks"]["Stop"][0]["hooks"][0]
        self.assertTrue(claude["async"] and codex["async"])
        self.assertEqual(claude["command"].split("\\")[-1], "powershell.exe")
        programs = [[claude["command"], *claude["args"]], codex["commandWindows"]]
        shutil.rmtree(self.package)
        scripts = self.local / "desktop-sounds/claude/0.1.0/scripts"

        def control(*args):
            result = run(self.shell + [scripts / "setup.ps1", sys.executable, "claude", *args],
                         cwd=self.tmp, env=self.env)
            self.assertResult(result, 0)

        control("volume", "--level", "0.25")
        control("mute")
        self.event("claude", "Stop")
        control("unmute")
        self.assertFalse(self.log.exists())
        processes = [subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      cwd=self.tmp, env=self.env) for cmd in programs]
        try:
            for proc in processes:
                proc.stdin.write(b'{"hook_event_name":"Stop","stop_hook_active":false}')
                proc.stdin.close()
                proc.stdin = None
            for proc in processes:
                out, err = proc.communicate(timeout=15)
                self.assertEqual((proc.returncode, out.strip(), err), (0, b"{}", b""))
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.kill()
                proc.wait()
        self.assertCountEqual(self.log.read_text(encoding="utf-8-sig").splitlines(),
                              [str(first / "stop.wav") + "|0.25", str(second / "stop.wav") + "|0.5"])
        control("volume", "--level", "0")
        self.event("claude", "Stop")
        self.assertEqual(len(self.log.read_text(encoding="utf-8-sig").splitlines()), 2)
        control("remove")
        self.assertEqual(read(self.tmp / "claude/settings.json"), {})
        self.assertTrue((first / "stop.wav").exists())


if __name__ == "__main__":
    unittest.main()
