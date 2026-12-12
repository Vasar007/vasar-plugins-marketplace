"""The shell extension owns only plugin eval and keeps working after a directory change."""
import os
from pathlib import Path
import shutil
import sys
import unittest

from support import REPO
from testkit import ScratchCase, run


class ShellTests(ScratchCase):
    def setUp(self):
        super().setUp()
        self.folder = self.tmp / "with spaces"
        self.folder.mkdir()
        (self.folder / "codex_eval.py").write_text(
            "import sys\nprint('eval', repr(sys.argv[1:]))\nsys.exit(2)\n", encoding="utf-8")

    @unittest.skipUnless(os.name != "nt" and shutil.which("bash"), "needs a POSIX Bash")
    def test_bash_forwards_stdin_arguments_and_exit_status(self):
        shutil.copy(REPO / "tools/codex-eval.sh", self.folder)
        native = self.tmp / "codex"
        native.write_text('#!/bin/sh\nprintf "native:%s\\n" "$1"\ncat\n', encoding="utf-8")
        native.chmod(0o755)
        env = dict(os.environ, PATH=str(self.tmp) + os.pathsep + os.environ["PATH"])
        result = run(["bash", "--noprofile", "--norc", "-c", """
source 'with spaces/codex-eval.sh'
cd /
printf 'message\\n' | codex 'a value'
codex plugin eval 'test plugin' --case 'one case'
"""], cwd=self.tmp, env=env)
        self.assertResult(result, 2, "native:a value\nmessage", "eval ['test plugin', '--case', 'one case']")

    @unittest.skipUnless(os.name == "nt" and shutil.which("pwsh"), "needs PowerShell on Windows")
    def test_powershell_leaves_native_cli_and_exit_code_intact(self):
        shutil.copy(REPO / "tools/codex-eval.ps1", self.folder)
        compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        run([compiler, "/nologo", f"/out:{self.folder / 'CodexEval.exe'}", REPO / "tools/CodexEval.cs"], check=True)
        shutil.copy(sys.executable, self.tmp / "codex.exe")
        env = dict(os.environ, PATH=os.pathsep.join([str(self.tmp), os.path.dirname(sys.executable), os.environ["PATH"]]))
        result = run(["pwsh", "-NoProfile", "-Command", r"""
. './with spaces/codex-eval.ps1'
Set-Location $HOME
'message' | codex -c 'import sys; print(sys.stdin.read().strip())'
codex -c 'import sys; print(repr(sys.argv[1:]))' -- npx -i a.png,b.png 'end path\'
codex plugin eval 'test plugin' --case 'one case'
exit $LASTEXITCODE
"""], cwd=self.tmp, env=env)
        self.assertResult(result, 2, "message", "['--', 'npx', '-i', 'a.png,b.png', 'end path\\\\']",
                          "eval ['test plugin', '--case', 'one case']")
