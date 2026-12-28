#!/usr/bin/env python3
"""Translate Codex events for the note guards in a trusted clone. Never approve a tool."""
import argparse
import contextlib
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

# No child can start before the guard is in its job, so the guard starts suspended (CREATE_SUSPENDED).
START_FLAGS = subprocess.CREATE_NO_WINDOW | 0x4 if os.name == "nt" else 0


class Blocked(Exception):
    """The operation violates a rule or the guard cannot check it."""


def root_path():
    value = os.environ.get("KB_DIR")
    if not value:
        # Some hosts pass shell settings to tools but not to hooks.
        pointer = Path.home() / ".codex" / "kb-root"
        if not pointer.is_file():
            return None
        value = pointer.read_text(encoding="utf-8-sig").strip()
    root = canonical(value)
    if not root.is_absolute() or not (root / "_agents/RULES.md").is_file():
        raise Blocked("Check the absolute KB_DIR or ~/.codex/kb-root path.")
    return root.resolve()


def canonical(path):
    if any(c in path for c in ('"', "\r", "\n", "\0")):
        raise Blocked("The note guard cannot represent this path.")
    if os.name == "nt":
        # Windows accepts both slashes in a device path. Only a long drive path has a plain form.
        if re.match(r"[\\/]{2}[?.][\\/]", path):
            if path[2] != "?" or not re.match(r"[A-Za-z]:[\\/]", path[4:]):
                raise Blocked("The note guard cannot map this device path.")
            path = path[4:]
        if ":" in path[len(Path(path).drive):] or any(
                s.endswith((" ", ".")) for s in Path(path).parts if s not in (".", "..")):
            raise Blocked("Ambiguous Windows path.")
    elif "\\" in path:
        raise Blocked("The note guard cannot represent a literal backslash.")
    return Path(path)


def targets(command):
    """Collect every edit before starting a guard. A move has two targets."""
    lines = command.strip("\n\r").split("\n")
    lines = [line.rstrip("\r") for line in lines]
    if not lines or lines[0].strip() != "*** Begin Patch" or lines[-1].strip() != "*** End Patch":
        raise Blocked("Unknown patch envelope.")
    edits, owner = [], False
    for line in lines[1:-1]:
        if line != line.lstrip() and re.match(
                r"\*\*\* (?:Add File:|Update File:|Delete File:|Move to:|Begin Patch|End Patch)", line.lstrip()):
            raise Blocked("Ambiguous patch header.")
        header = re.fullmatch(r"\*\*\* (Add File|Delete File|Update File|Move to): (.+)", line)
        if header:
            action, name = header.groups()
            if name.strip() != name:
                raise Blocked("Ambiguous patch path.")
            target = canonical(name)
            if action == "Move to" and owner:
                raise Blocked("Do not move the owner decisions.")
            owner = target.name.lower() == "owner-decisions.md"
            edits.append((action, target))
        elif line.startswith("***") and line != "*** End of File":
            raise Blocked("Unknown patch header.")
        elif line.startswith("-") and owner:
            if line[1:].lstrip().startswith("|"):
                raise Blocked("Keep the existing decision rows. Append a new row instead.")
    if not edits:
        raise Blocked("No file targets in the patch.")
    return edits


def bash():
    if os.name != "nt":
        return "bash"
    # The Windows system bash starts WSL. Use Git for Windows directly.
    for name in ("ProgramW6432", "ProgramFiles", "LOCALAPPDATA"):
        if os.environ.get(name):
            base = Path(os.environ[name])
            if name == "LOCALAPPDATA":
                base /= "Programs"
            exe = base / "Git/bin/bash.exe"
            if exe.is_file():
                return str(exe)
    git = shutil.which("git.exe")
    if git and Path(git).is_absolute():
        exe = Path(git).resolve().parent.parent / "bin/bash.exe"
        if exe.is_file():
            return str(exe)
    raise Blocked("Install Git for Windows to run the note guards.")


@contextlib.contextmanager
def process_tree(proc):
    """Let a suspended guard run, and yield a function that ends it with its children."""
    if os.name != "nt":
        yield lambda: os.killpg(proc.pid, signal.SIGKILL)
        return
    # Git Bash starts children that taskkill /T does not find. A job object holds all of them.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = kernel.OpenProcess.restype = ctypes.c_void_p
    job = ctypes.c_void_p(kernel.CreateJobObjectW(None, None))
    # PROCESS_TERMINATE, PROCESS_SET_QUOTA and PROCESS_SUSPEND_RESUME.
    handle = ctypes.c_void_p(kernel.OpenProcess(0x0901, False, proc.pid))
    try:
        assigned = kernel.AssignProcessToJobObject(job, handle)
        if ctypes.WinDLL("ntdll").NtResumeProcess(handle):
            proc.kill()
            raise Blocked("Cannot start the note guard.")
        yield lambda: assigned and kernel.TerminateJobObject(job, 1) or proc.kill()
    finally:
        kernel.CloseHandle(handle)
        kernel.CloseHandle(job)


def launch(root, cmd, payload, cwd, budget):
    env = dict(os.environ, KB_DIR=root.as_posix(), KB_EXTRA_ROOT=root.as_posix(), PYTHONUTF8="1")
    for key in ("BASH_ENV", "ENV", "CLAUDE_CODE_REMOTE", "KB_GARDENER", "GIT_DIR", "GIT_WORK_TREE"):
        env.pop(key, None)
    # A child of the guard can keep a pipe open after the limit. A file never blocks the hook.
    with tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        source.write(json.dumps(payload, ensure_ascii=False).encode())
        source.seek(0)
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=source, stdout=out, stderr=err,
                                start_new_session=os.name != "nt",
                                creationflags=START_FLAGS)
        with process_tree(proc) as end:
            try:
                proc.wait(budget)
            except subprocess.TimeoutExpired:
                end()
                proc.wait(1)
                raise
        out.seek(0)
        err.seek(0)
        return subprocess.CompletedProcess(cmd, proc.returncode, out.read(), err.read())


def start_warnings(root, cwd, transcript):
    script = root / "_agents/hooks/session-start.sh"
    try:
        if not script.is_file():
            return ""
        source = script.read_text(encoding="utf-8")
        if "# KB_CODEX_START_V1" not in source.splitlines():
            return ""
        # Run the exact text that passed the version test. An older copy can start a sync.
        cmd = [bash(), "-c", source, script.as_posix(), "--codex"]
        proc = launch(root, cmd, {"cwd": cwd.as_posix(), "transcript_path": transcript}, cwd, 6)
        if not proc.returncode:
            return proc.stdout.decode("utf-8").strip()
    except (Blocked, OSError, ValueError, subprocess.TimeoutExpired):
        pass
    return "KB startup warnings unavailable. Read the latest gardener report and sync status."


def run_guard(root, name, payload, cwd, deadline=None):
    hooks = root / "_agents/hooks"
    if name == "git":
        shell = "powershell" if os.name == "nt" else "bash"
        cmd = [sys.executable, "-I", "-B", str(hooks / "guard_checks.py"), "git", root.as_posix(), "--shell", shell]
    else:
        cmd = [bash(), (hooks / (name + ".sh")).as_posix()]
    budget = 2 if name == "session-end" else 15
    if deadline is not None:
        budget = min(budget, deadline - time.monotonic())
        if budget <= 0:
            raise Blocked("Not enough time to check this patch. Split it into smaller edits.")
    try:
        proc = launch(root, cmd, payload, cwd, budget)
    except subprocess.TimeoutExpired as exc:
        raise Blocked(f"{name} timed out. Check the clone and split large patches.") from exc
    if proc.returncode:
        reason = proc.stderr.decode("utf-8", "replace").strip()
        raise Blocked(reason or f"{name} exited with {proc.returncode}.")


def patch(root, cwd, payload, command, before):
    deadline = time.monotonic() + 105
    paths = {}
    for action, target in targets(command):
        path = cwd / target
        real = path.resolve()
        # Guard both the directory entry and its destination for links and moves.
        for item in (Path(os.path.abspath(path)), real):
            canonical(str(item))
            if item.is_relative_to(root):
                rel = item.relative_to(root)
                if not rel.parts or rel.parts[0].lower() == ".git":
                    raise Blocked("Do not patch the clone or its Git metadata.")
                if before and item.name.lower() == "owner-decisions.md" and item.exists():
                    if action != "Update File" or target.name.lower() != item.name.lower():
                        raise Blocked("Do not replace, delete or move the owner decisions.")
                if before and os.name == "nt":
                    # Bash uses case-sensitive patterns, even in a Windows clone.
                    parts = [part.lower() for part in rel.parts]
                    if parts[:2] == ["_projects", "kb"]:
                        parts[1] = "KB"
                    item = root.joinpath(*parts)
            if before or (item.is_relative_to(root) and item.suffix.lower() == ".md" and item.is_file()):
                paths[item] = None
    errors = []
    for path in paths:
        try:
            run_guard(root, "guard" if before else "check-note",
                      dict(payload, tool_input={"file_path": path.as_posix()}), cwd, deadline)
        except Blocked as error:
            if before:
                raise
            errors.append(str(error))
    if errors:
        raise Blocked("\n".join(errors))


def context(event, message):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}))


def handle(data):
    event = data["hook_event_name"]
    transcript = data.get("transcript_path") or ""
    if event in ("SessionStart", "SubagentStart") and "kb-unlock" in (data["cwd"] + transcript).lower():
        context(event, "Unlock session. Do not write to the KB or memory.")
        return
    root = root_path()
    if root is None:
        return
    sid = data["session_id"]
    if not isinstance(sid, str) or not re.fullmatch(r"[\w.:-]+", sid):
        raise Blocked("Missing or invalid session ID.")
    if event == "SessionEnd":
        run_guard(root, "session-end", {"session_id": sid}, root)
        return
    cwd = canonical(data["cwd"])
    if not cwd.is_absolute():
        raise Blocked("Missing absolute working directory.")
    if event in ("SessionStart", "SubagentStart"):
        message = f"KB root: {root.as_posix()}. Read _agents/RULES.md and follow the search and write rules."
        if event == "SessionStart":
            warnings = start_warnings(root, cwd, transcript)
            if warnings:
                message += "\n" + warnings
        context(event, message)
        return
    tool = data["tool_name"]
    args = data["tool_input"]
    command = args["command"]
    if not isinstance(command, str):
        raise Blocked("Expected a text command.")
    if args.get("workdir"):
        cwd = cwd / canonical(args["workdir"])
    cwd = cwd.resolve()
    payload = {"cwd": cwd.as_posix(), "session_id": sid, "transcript_path": transcript}
    if tool == "apply_patch":
        patch(root, cwd, payload, command, event == "PreToolUse")
    elif tool == "Bash" and event == "PreToolUse" and (root / ".git").is_dir():
        if "git" in command.lower():
            run_guard(root, "git", dict(payload, tool_input={"command": command}), cwd)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    data = {}
    try:
        data = json.load(sys.stdin.buffer)
        handle(data)
    except (Blocked, KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
        reason = f"KB guard: {exc}"
        if isinstance(data, dict) and data.get("hook_event_name") == "PreToolUse":
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                              "permissionDecision": "deny", "permissionDecisionReason": reason}}))
            return
        print(reason, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
