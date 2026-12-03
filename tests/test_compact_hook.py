"""Tests for the PreCompact hook of the dev-essentials plugin. They run the command of hooks.json in real shells."""
import json
import shutil
import unittest
from pathlib import Path

from support import REPO, tool_missing
from testkit import ScratchCase, run

PLUGIN = REPO / "essentials/dev-essentials"
TEXT = "compact-instructions.txt"
# Claude Code cuts the stdout of a PreCompact hook at this many characters.
STDOUT_CAP = 10_000


def hook_commands():
    hooks = json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
    return [hook["command"] for group in hooks["PreCompact"] for hook in group["hooks"]]


def shells():
    """The installed shells that can run a hook: sh and bash, and PowerShell on Windows without Git Bash.

    On Windows, start the test from Git Bash, as docs/testing.md says. In PowerShell, "bash" can be the bash of WSL.
    """
    paths = [path for path in map(shutil.which, ("sh", "bash", "powershell", "pwsh")) if path]
    return [[path, "-c"] if Path(path).stem in ("sh", "bash") else [path, "-NoProfile", "-NonInteractive", "-Command"]
            for path in paths]


class CompactHookTests(ScratchCase):
    def setUp(self):
        super().setUp()
        self.shells = shells()
        if not self.shells:
            tool_missing(self, "no shell found")

    def install(self, with_text=True):
        """A copy of the hooks folder in a plugin folder with a space in its path, as Claude Code installs it."""
        root = self.tmp / "a plugin"
        shutil.copytree(PLUGIN / "hooks", root / "hooks")
        if not with_text:
            (root / "hooks" / TEXT).unlink()
        return root

    def run_hook(self, shell, root):
        command, = hook_commands()
        return run([*shell, command.replace("${CLAUDE_PLUGIN_ROOT}", root.as_posix())], stdin="{}")

    def test_each_shell_prints_the_instructions(self):
        root = self.install()
        expected = (PLUGIN / "hooks" / TEXT).read_text(encoding="utf-8").split()
        for shell in self.shells:
            with self.subTest(shell=shell[0]):
                result = self.run_hook(shell, root)
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertEqual(result.stdout.split(), expected)
                self.assertLess(len(result.stdout), STDOUT_CAP)
                # Claude Code reads stdout that starts with "{" as JSON, and not as instructions.
                self.assertFalse(result.stdout.lstrip().startswith("{"))

    def test_a_missing_text_file_never_blocks_the_compaction(self):
        root = self.install(with_text=False)
        for shell in self.shells:
            with self.subTest(shell=shell[0]):
                # Exit code 2 blocks a compaction.
                self.assertNotEqual(self.run_hook(shell, root).returncode, 2)


if __name__ == "__main__":
    unittest.main()
