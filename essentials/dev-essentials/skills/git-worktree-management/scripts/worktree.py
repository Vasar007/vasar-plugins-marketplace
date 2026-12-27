#!/usr/bin/env python3
"""Make, remove, and prune the git worktrees of a repository below its folder .worktrees/.

The skill git-worktree-management runs this script. It needs Python 3.8 or later and git 2.31 or later,
and it uses only the standard library. It asks for no input: git gets no terminal prompt, so a fetch that
needs a password fails. The repository root is the main worktree, the first entry of "git worktree list".
In a repository with a separate git folder, that entry is the git folder or the folder above it. Then the
root is the folder whose .git file names the git folder: the folder of the work tree, or the nearest one
above it.
The folder of a branch is <root>/.worktrees/<branch>, with the slashes of the branch name. The
script refuses each path outside that folder.

Subcommands:
  create <branch> [--base <branch>] [--add-exclude] [--plan]
      1. Check the branch name, the path, and the ignore rule for .worktrees/. If no rule ignores
         the folder, refuse, or with --add-exclude add the line "/.worktrees/" to the root
         .gitignore file. It also refuses a rule of a .gitignore file
         that starts with "!", a name with a part that differs from a part of a local branch only in
         case on a file system with no case, and a path inside another worktree.
      2. Pick the case. B: the local branch exists. C: only origin has the branch. A: a new branch from
         origin/<base>, and origin must have that base. Without --base, the base is the branch of
         origin/HEAD.
      3. Fetch the start branch from origin (cases A and C), and run "git worktree add". In cases A and C,
         the new branch has no upstream (--no-track).
      4. Bootstrap: remove the upstream of the branch if it has one, and copy .claude/settings.local.json
         of the main worktree if git ignores that file and the new worktree has no such file. Then copy
         each file of the main worktree that the file .worktreeinclude of the main worktree names. That
         file uses the syntax of .gitignore, as in Claude Code. The script copies a file only if git does
         not track it, git ignores it in the new worktree, and the new worktree has no such file.
      With --plan, do step 1 and step 2 only: print the plan and change nothing. A missing ignore rule
      then gives an IGNORE line and no refusal.
  prove <branch> <method> <head> <merge> <target>
      For a local branch that no worktree uses, prove a squash or regular merge. Do not delete the branch.
      First confirm the merged PR, its repository and branches on the host. Fetch the target from origin.
      Give the method (squash or merge) and both full commit IDs from the merge record, never from current tips.
      The proof needs git merge-tree --write-tree. It reads origin and replays the merge against its first
      parent in a temporary object store. Keep other writers out until cleanup ends.
  remove <branch> [--merged METHOD HEAD MERGE TARGET] [--apply]
      For cleanup after a merge, use --merged with the same evidence as prove. Require the exact worktree,
      branch and head, with no pending operation or ignored files. Keep --merged on the run with --apply.
      Without --apply, print the plan and change nothing. With --apply, run "git worktree remove <path>".
      It refuses a folder that git does not list, a locked worktree, a worktree with a change or an
      untracked file, a tracked file with the flag skip-worktree or assume-unchanged, another worktree
      inside this one, a git repository inside it (the script looks for a .git entry, a bare
      repository, or a separate git folder in every subfolder, and refuses a folder that it cannot
      read), a detached HEAD whose commits no branch, tag, or remote branch holds, and a run from a
      folder inside the worktree.
      It never passes --force. The removal also deletes the ignored files of the worktree, and an IGNORED
      line names each one first. The branch and its commits stay.
  prune [--apply]
      Without --apply, print the entries that "git worktree prune" removes and change nothing. With
      --apply, run it. It refuses if an entry is outside .worktrees/, or if the detached HEAD of an
      entry has commits that no branch, tag, or remote branch holds. A prune deletes no folder. It removes
      only the git data of a worktree whose folder is gone.

Each subcommand also takes --repo <folder> (default: the current folder).

Output on stdout, one fact on each line: MODE, REPO, REF, PATH, CASE, BASE, IGNORE, EXCLUDE, FETCHED,
MADE, UPSTREAM, SETTINGS, INCLUDE, BRANCH, HEAD, FOLDER, CHANGED, HIDDEN, IGNORED, PRUNE, REFUSED, STEP,
FAILED, LEFT, and REMOVED. The last line is RESULT. A line shows at most 300 characters, and then the count of
the other characters. The PATH line is never cut. At most 20 lines of each kind of path come, and then
one line gives the count of the others. A path or a name with a character that is not printable prints as a JSON string.

If a create stops after a FAILED line, each LEFT line names what the failed step left: a branch, a
folder, or a worktree that git lists. If a bootstrap step fails, the worktree exists, and the RESULT line
says so. Do that step by hand.

Exit codes: 0 = done, or the plan is ready, 1 = a git step or a bootstrap step failed (a FAILED line),
or the script failed with a Python traceback, 2 = usage error or setup error (no git, git older than
2.31, no git work tree, a bare repository, or a git command that fails during the checks), 3 = refused
(a REFUSED line). Nothing changes with exit code 2 or 3.

Examples:
  python3 -I worktree.py create feature/tasks/1370383-add-export --base main --add-exclude
  python3 -I worktree.py remove feature/tasks/1370383-add-export --apply
  python3 -I worktree.py prune
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

REMOTE = "origin"
FOLDER = (".worktrees",)
EXCLUDE_LINE = ".worktrees/"
SETTINGS = (".claude", "settings.local.json")
INCLUDE_FILE = ".worktreeinclude"
MIN_GIT = (2, 31)
REMOTE_COMMANDS = ("ls-remote", "fetch")
REMOTE_SECONDS = 120
LINE_CHARS = 300
MAX_PATHS = 20


class Stop(Exception):
    """A setup error. main() prints its text and returns exit code 2."""


class Refused(Exception):
    """A reason to change nothing. main() prints a REFUSED line and returns exit code 3."""


class Failed(Exception):
    """A git step that failed after the checks. The text names the step and the git error."""


def show(text):
    """The text for one output line. A text with a character that is not printable becomes a JSON string."""
    return text if text.isprintable() else json.dumps(text)


def emit(line, whole=False):
    """Print one output line with at most LINE_CHARS characters of it. With whole, print each character."""
    if len(line) > LINE_CHARS and not whole:
        line = f"{line[:LINE_CHARS]} ... {len(line) - LINE_CHARS} more characters"
    print(line)


def emit_all(kind, items):
    """Print one line for each item, at most MAX_PATHS of them, and one line with the count of the others."""
    for item in items[:MAX_PATHS]:
        emit(f"{kind} {show(item)}")
    if len(items) > MAX_PATHS:
        emit(f"{kind} ... {len(items) - MAX_PATHS} more")


def git_result(cwd, *args, data=None, environment=None):
    """Run git with no terminal prompt. Return its exit code, its stdout, and its stderr as one line.

    Git gets the bytes of data as its input, or no input. A command that talks to the remote gets REMOTE_SECONDS. After that time, git stops, and the exit code is 124.
    Git also stops an http transfer that gets no data for that time. The output of git is in English.
    """
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE="C")
    if args[0] == "status":
        env["GIT_OPTIONAL_LOCKS"] = "0"
    if environment:
        env.update(environment)
    seconds = REMOTE_SECONDS if args[0] in REMOTE_COMMANDS else None
    if seconds is not None:
        # On Windows, the http helper of git holds the pipes, so the timeout alone does not end the wait.
        args = ("-c", "http.lowSpeedLimit=1", "-c", f"http.lowSpeedTime={seconds}", *args)
    try:
        source = {"stdin": subprocess.DEVNULL} if data is None else {"input": data}
        result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, env=env, timeout=seconds, **source)
    except subprocess.TimeoutExpired:
        return 124, "", f"no answer after {seconds} seconds"
    err = " ".join(result.stderr.decode("utf-8", "replace").split())
    return result.returncode, result.stdout.decode("utf-8", "surrogateescape"), err


def git(cwd, *args):
    """Run git and return its stdout. A git command that fails stops the script with exit code 2."""
    code, out, err = git_result(cwd, *args)
    if code != 0:
        raise Stop(f"git {args[0]} failed: {err}")
    return out


def norm(path):
    """The real path in a form that compares right, also on a file system with no case."""
    return os.path.normcase(os.path.realpath(str(path)))


def inside(path, folder):
    """True if path is below folder, after links are resolved."""
    child, parent = norm(path), norm(folder)
    try:
        return child != parent and os.path.commonpath([child, parent]) == parent
    except ValueError:  # Two drives on Windows.
        return False


class Entry:
    """One worktree that "git worktree list --porcelain" prints."""

    def __init__(self, fields):
        self.path = Path(fields["worktree"])
        self.head = fields.get("HEAD", "")
        self.branch = fields.get("branch")
        self.bare = "bare" in fields
        self.locked = fields.get("locked")
        self.prunable = fields.get("prunable")


def list_worktrees(cwd):
    entries = []
    for block in git(cwd, "worktree", "list", "--porcelain").split("\n\n"):
        fields = {}
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            fields[key] = value
        if "worktree" in fields:
            entries.append(Entry(fields))
    return entries


def git_folder_of(folder):
    """The git folder that the .git file of a folder names, in the form of norm(). None with no such file."""
    try:
        text = (folder / ".git").read_text(encoding="utf-8", errors="surrogateescape")
    except OSError:  # No .git entry, or .git is a folder.
        return None
    if not text.startswith("gitdir:"):
        return None
    return norm(folder / text[len("gitdir:"):].strip())


def main_root(folder, first, common):
    """The folder of the main worktree.

    "git worktree list" names the main worktree first. Git makes that entry from the common git folder: it
    cuts a last part ".git". So in a repository with a separate git folder, the entry is the git folder or
    the folder above it, and git prints the main worktree nowhere. The .git file of the main worktree names
    the git folder, and each worktree of this script is below the main worktree. So the root is the first
    such folder, from the work tree of the given folder upward. With no such folder, the first entry is the
    root. Known limit: for a separate git folder with the name ".git", a run that starts outside the main
    worktree gets the folder above that git folder, because git gives no way to tell it from a plain repository.
    """
    code, out, _ = git_result(folder, "rev-parse", "--path-format=absolute", "--show-toplevel")
    top = Path(out.strip()) if code == 0 else None  # The command fails in a git folder, which is no work tree.
    for candidate in (top, *top.parents) if top else ():
        if git_folder_of(candidate) == norm(common):
            return candidate
    if norm(first) != norm(common):
        return first
    raise Stop(f"the repository has the separate git folder {show(common)}, and no folder from "
               f"{show(str(top or folder))} upward is its main worktree. Give --repo <main worktree>")


class Repo:
    """The main worktree and the folder of the worktrees of the repository that holds --repo."""

    def __init__(self, folder):
        code, out, err = git_result(folder, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if code != 0:
            raise Stop(f"not inside a git repository ({err}): {show(str(folder))}")
        if "\n" in out.rstrip("\n"):  # "git worktree list --porcelain" ends each path at a line break.
            raise Stop("the path of the repository has a line break")
        entries = list_worktrees(folder)
        if not entries or entries[0].bare:
            raise Stop("a bare repository has no main worktree")
        self.common = Path(out.rstrip("\n"))
        self.root = main_root(folder, entries[0].path, str(self.common))
        self.folder = self.root.joinpath(*FOLDER)
        if not inside(self.folder, self.root) or self.folder.resolve() != self.root.resolve() / self.folder.name:
            raise Stop(f"the folder {show(str(self.folder))} is not inside the repository")

    def entries(self):
        return list_worktrees(self.root)

    def entry_at(self, path):
        return next((entry for entry in self.entries() if norm(entry.path) == norm(path)), None)

    def path_of(self, ref):
        path = self.folder.joinpath(*ref.split("/"))
        if not inside(path, self.folder):
            raise Refused(f"the path {show(str(path))} is outside {EXCLUDE_LINE}")
        return path


def check_branch(repo, name, what):
    """Refuse a name that is not a valid branch name, for example one with '..', '@{', or a leading '.' or '-'."""
    if not name or name == "@" or not name.isprintable():
        raise Refused(f"{what} {show(name)} is not a valid branch name")
    code, out, _ = git_result(repo.root, "check-ref-format", "--branch", name)
    if code != 0 or out.strip() != name:
        raise Refused(f"{what} {show(name)} is not a valid branch name")


def case_twin(repo, ref):
    """The part of a local branch that differs from ref only in case, if the file system has no case. Else None."""
    if git_result(repo.root, "config", "--type=bool", "core.ignorecase")[1].strip() != "true":
        return None
    parts = ref.split("/")
    for name in git(repo.root, "for-each-ref", "--format=%(refname)", "refs/heads").splitlines():
        branch = name[len("refs/heads/"):]
        for mine, other in zip(parts, branch.split("/")):
            if mine != other:
                if mine.casefold() == other.casefold():
                    return f"the part {other} of the local branch {branch} differs from {mine}"
                break
    return None


def has_ref(repo, ref):
    return git_result(repo.root, "show-ref", "--verify", "--quiet", ref)[0] == 0


def short(sha):
    return sha[:12] if sha else "none"


def loose_commits(repo, entry):
    """The count of the commits of a detached HEAD that no branch, tag, or remote branch holds."""
    if entry.branch is not None or not entry.head.strip("0"):
        return 0
    return int(git(repo.root, "rev-list", "--count", entry.head, "--not", "--branches", "--tags", "--remotes").strip())


def find_base(repo, base):
    """The base branch: --base, or the branch of origin/HEAD. Return the name and where it came from."""
    if base is not None:
        check_branch(repo, base, "the base")
        return base, "from --base"
    code, out, _ = git_result(repo.root, "symbolic-ref", "--quiet", f"refs/remotes/{REMOTE}/HEAD")
    prefix = f"refs/remotes/{REMOTE}/"
    if code != 0 or not out.strip().startswith(prefix):
        raise Refused(f"{REMOTE}/HEAD is not set, so the base branch is not known. Give --base <branch>")
    name = out.strip()[len(prefix):]
    check_branch(repo, name, "the base")
    return name, f"from {REMOTE}/HEAD"


def ignore_rule(repo):
    """The git rule that ignores the worktree folder, or None. check-ignore needs no real file."""
    target = EXCLUDE_LINE + "placeholder"
    code, out, _ = git_result(repo.root, "check-ignore", "-v", target)
    if code != 0 or not out.startswith(".gitignore:"):
        return None
    rule = out.split("\t", 1)[0].strip()
    if git_result(repo.root, "check-ignore", "-q", target)[0] != 0:
        raise Refused(f"the rule {show(rule)} keeps {EXCLUDE_LINE} not ignored. Change the rule first")
    pattern = rule.split(":", 2)[-1]
    if pattern not in (EXCLUDE_LINE, "/" + EXCLUDE_LINE, "**/" + EXCLUDE_LINE):
        return None
    return rule


class TemporaryWorktrees:
    """
    Create detached checkouts in one private folder. The caller removes the paths in made,
    including any checkout left by a failed post-checkout hook.
    """

    def __init__(self, top):
        self.top = top
        self.checkout = None
        self.made = []

    def add(self, name, sha):
        try:
            if self.checkout is None:
                repo = Repo(self.top)
                if ignore_rule(repo) is None:
                    return None, f"the root .gitignore must ignore {EXCLUDE_LINE}"
                repo.folder.mkdir(exist_ok=True)
                folder = repo.folder.resolve(strict=True)
                if folder != repo.root.resolve() / repo.folder.name:
                    return None, "the worktree folder is a link"
                self.checkout = Path(tempfile.mkdtemp(dir=folder, prefix="review-loop-fc-"))
            path = self.checkout / name
            if (path.parent != self.checkout or self.checkout.resolve(strict=True) != self.checkout
                    or os.path.lexists(path)):
                return None, f"cannot reserve {show(str(path))}"
            try:
                code, _, err = git_result(self.top, "worktree", "add", "--detach", str(path), sha)
            finally:
                if path.exists():
                    self.made.append(path)
            return (path, None) if code == 0 else (None, err)
        except (Stop, Refused, Failed, OSError, RuntimeError) as error:
            return None, str(error)


def fetch(repo, branch):
    code, _, err = git_result(repo.root, "fetch", "--quiet", REMOTE,
                              f"+refs/heads/{branch}:refs/remotes/{REMOTE}/{branch}")
    if code != 0:
        raise Failed(f"git fetch: {err}")
    emit(f"FETCHED {REMOTE} {show(branch)}")


def remote_has(repo, branch):
    """True if origin has the branch. The whole name must match."""
    code, out, err = git_result(repo.root, "ls-remote", "--heads", REMOTE, f"refs/heads/{branch}")
    if code != 0:
        raise Failed(f"git ls-remote: {err}")
    return f"refs/heads/{branch}" in [line.split("\t", 1)[-1] for line in out.splitlines()]


def plan_create(repo, args):
    """Check everything that create needs. Print the facts and return the case, the start point, and the path."""
    ref = args.ref
    check_branch(repo, ref, "the branch")
    path = repo.path_of(ref)
    emit(f"REF {show(ref)}")
    emit(f"PATH {show(str(path))}", whole=True)
    twin = case_twin(repo, ref)
    if twin is not None:
        raise Refused(f"{show(twin)} only in the case of letters, and this file system has no case. "
                      "Use the same letters")
    entries = repo.entries()
    if any(norm(entry.path) == norm(path) for entry in entries):
        raise Refused("git already lists a worktree at this path. Use it, or remove it first")
    outer = next((entry for entry in entries if inside(entry.path, repo.folder) and inside(path, entry.path)), None)
    if outer is not None:
        raise Refused(f"the path is inside the worktree {show(str(outer.path))}")
    if os.path.lexists(str(path)):
        raise Refused("the folder exists, and git does not list it as a worktree. Look at its files first")
    holder = next((entry for entry in entries if entry.branch == f"refs/heads/{ref}"), None)
    if holder is not None:
        raise Refused(f"the branch is checked out in the worktree {show(str(holder.path))}")
    rule = ignore_rule(repo)
    if rule is None and not args.add_exclude and not args.plan:
        raise Refused(f"no root .gitignore rule ignores {EXCLUDE_LINE}. Add it to .gitignore, or run again with --add-exclude")
    if has_ref(repo, f"refs/heads/{ref}"):
        case, start = "B", None
        emit("CASE B: the local branch")
    elif remote_has(repo, ref):
        case, start = "C", ref
        emit(f"CASE C: a new local branch from {REMOTE}/{show(ref)}")
    else:
        base, source = find_base(repo, args.base)
        if not remote_has(repo, base):
            raise Refused(f"{REMOTE} has no branch {show(base)}. Give --base <branch> with a branch of {REMOTE}")
        case, start = "A", base
        emit(f"CASE A: a new branch from {REMOTE}/{show(base)}")
        emit(f"BASE {show(base)} ({source})")
    if case != "A" and args.base is not None:
        emit(f"BASE {show(args.base)} not used, because the branch exists")
    if rule is not None:
        emit(f"IGNORE {EXCLUDE_LINE} is ignored by {show(rule)}")
    else:
        emit(f"IGNORE none. No root .gitignore rule ignores {EXCLUDE_LINE}")
    return case, start, path, rule


def add_exclude(repo):
    """Keep local excludes from masking a missing shared rule."""
    exclude = repo.root / ".gitignore"
    try:
        if exclude.is_symlink() or (exclude.exists() and not exclude.is_file()):
            raise Failed(f"the write of the exclude file {show(str(exclude))}: expected a regular file")
        text = exclude.read_bytes() if exclude.exists() else b""
        if b"\0" in text or b"/.worktrees/" in text.splitlines():
            raise Failed("check the encoding and the rules of .gitignore")
        newline = b"\r\n" if b"\r\n" in text else b"\n"
        with exclude.open("ab") as out:
            out.write((b"" if not text or text.endswith(b"\n") else newline) + b"/.worktrees/" + newline)
    except OSError as error:
        raise Failed(f"the write of the exclude file {show(str(exclude))}: {error.strerror or error}") from error
    emit(f"EXCLUDE added /{EXCLUDE_LINE} to {show(str(exclude))}")
    if ignore_rule(repo) is None:
        raise Failed("git does not ignore .worktrees/ after the change to .gitignore")


def report_left(repo, path):
    """After a failed step, print a LEFT line for the folder and for the worktree entry of git, if they exist."""
    if os.path.lexists(str(path)):
        emit(f"LEFT folder {show(str(path))}")
    try:
        listed = repo.entry_at(path) is not None
    except Stop as error:
        emit(f"LEFT unknown: {error}")
        return
    if listed:
        emit(f"LEFT worktree {show(str(path))}, which git lists")


def bootstrap(repo, ref, path):
    """The steps after git worktree add. Return the number of steps that failed."""
    failed = 0
    try:
        code, out, _ = git_result(repo.root, "config", "--get", f"branch.{ref}.merge")
        if code == 0:
            git(repo.root, "branch", "--unset-upstream", ref)
            emit(f"UPSTREAM removed, it was {show(out.strip())}")
        else:
            emit("UPSTREAM none")
    except Stop as error:
        failed += 1
        emit(f"FAILED the removal of the upstream: {error}")
    source, target = repo.root.joinpath(*SETTINGS), path.joinpath(*SETTINGS)
    try:
        if not source.is_file():
            emit("SETTINGS none in the main worktree")
        elif os.path.lexists(str(target)):
            emit("SETTINGS the branch has its own .claude/settings.local.json, so it stays")
        elif git_result(path, "check-ignore", "-q", "/".join(SETTINGS))[0] != 0:
            emit("SETTINGS not copied: git does not ignore .claude/settings.local.json, so the copy would be an "
                 "untracked file")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(source), str(target))
            emit("SETTINGS copied .claude/settings.local.json")
    except OSError as error:
        failed += 1
        emit(f"FAILED the copy of .claude/settings.local.json: {error}")
    failed += copy_included(repo, path)
    return failed


def included_files(repo):
    """The files of the main worktree that .worktreeinclude names and git does not track, or None with no such file.

    Git reads the patterns, so they have the syntax of .gitignore. The SETTINGS step owns .claude/settings.local.json.
    A name that ends with "/" is a nested repository, for example a linked worktree, and is not a file.
    Git lists the files of a separate git folder inside the main worktree as untracked, and they are not files to copy.
    """
    source = repo.root / INCLUDE_FILE
    if not source.is_file():
        return None
    out = git(repo.root, "ls-files", "-z", "--others", "--ignored", f"--exclude-from={source}")
    settings = "/".join(SETTINGS)
    names = [name for name in out.split("\0") if name and not name.endswith("/") and name != settings]
    if inside(repo.common, repo.root):
        names = [name for name in names if not inside(repo.root / name, repo.common)]
    return names


def ignored_names(path, names):
    """The names that git ignores in the worktree at path. One git process tests all names."""
    if not names:
        return set()
    # Git reads a name that starts with ":" as pathspec magic. With "./" before it, each name is a plain path.
    data = "\0".join(f"./{name}" for name in names).encode("utf-8", "surrogateescape")
    code, out, err = git_result(path, "check-ignore", "-z", "--stdin", data=data)
    if code not in (0, 1):  # 1 = git ignores none of the names.
        raise Stop(f"git check-ignore failed: {err}")
    return {name[2:] for name in out.split("\0") if name}


def copy_included(repo, path):
    """Copy each file that .worktreeinclude names into the new worktree. Return the number of copies that failed."""
    try:
        names = included_files(repo)
    except Stop as error:
        emit(f"FAILED the list of the files of {INCLUDE_FILE}: {error}")
        return 1
    if names is None:
        emit(f"INCLUDE none: the main worktree has no {INCLUDE_FILE}")
        return 0
    if not names:
        emit(f"INCLUDE none: {INCLUDE_FILE} names no untracked file of the main worktree")
        return 0
    shown, failed = 0, 0

    def report(line):
        nonlocal shown
        shown += 1
        if shown <= MAX_PATHS:
            emit(f"INCLUDE {line}")

    candidates = []
    for name in names:
        try:
            if (repo.root / name).is_symlink() or not (repo.root / name).is_file():
                report(f"skipped {show(name)}: not a regular file")
            elif os.path.lexists(str(path / name)):
                report(f"kept {show(name)}: the branch has its own")
            else:
                candidates.append(name)
        except OSError as error:
            failed += 1
            emit(f"FAILED the copy of {show(name)}: {error}")
    try:
        ignored = ignored_names(path, candidates)
    except Stop as error:
        emit(f"FAILED the ignore test of the files of {INCLUDE_FILE}: {error}")
        return failed + 1
    for name in candidates:
        if name not in ignored:
            report(f"skipped {show(name)}: git does not ignore it in the worktree")
            continue
        try:
            (path / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(str(repo.root / name), str(path / name))  # copy() keeps the mode, so a script stays executable.
            report(f"copied {show(name)}")
        except OSError as error:
            failed += 1
            emit(f"FAILED the copy of {show(name)}: {error}")
    if shown > MAX_PATHS:
        emit(f"INCLUDE ... {shown - MAX_PATHS} more")
    return failed


def create(repo, args):
    emit("MODE CREATE")
    emit(f"REPO {show(str(repo.root))}")
    try:
        case, start, path, rule = plan_create(repo, args)
    except Failed as error:
        emit(f"FAILED {error}")
        emit("RESULT: FAILED. Nothing changed.")
        return 1
    ref = args.ref
    if case == "B":
        command = ["worktree", "add", str(path), ref]
    else:
        command = ["worktree", "add", "--no-track", "-b", ref, str(path), f"refs/remotes/{REMOTE}/{start}"]
    if args.plan:
        if rule is None and args.add_exclude:
            emit(f"STEP add /{EXCLUDE_LINE} to the root .gitignore")
        if case != "B":
            emit(f"STEP git fetch {REMOTE} {show(start)}")
        emit(f"STEP git {show(' '.join(command))}")
        names = included_files(repo)
        if names is not None:
            emit(f"STEP copy the files that {INCLUDE_FILE} names: {len(names)}")
        emit("RESULT: READY. Nothing changed. Run again without --plan.")
        return 0
    try:
        if rule is None:
            add_exclude(repo)
        if case != "B":
            fetch(repo, start)
        code, _, err = git_result(repo.root, *command)
        if code != 0:
            raise Failed(f"git worktree add: {err}")
    except Failed as error:
        emit(f"FAILED {error}")
        code, out, _ = git_result(repo.root, "rev-parse", "--verify", "--quiet", f"refs/heads/{ref}")
        if case != "B" and code == 0:
            emit(f"LEFT branch {show(ref)} at {short(out.strip())}, made by git worktree add -b. It has no new commit")
        report_left(repo, path)
        emit("RESULT: FAILED. No worktree was made.")
        return 1
    emit(f"MADE {show(str(path))}")
    failed = bootstrap(repo, ref, path)
    if failed:
        emit(f"RESULT: CREATED, BUT BOOTSTRAP STEPS FAILED: {failed}. The worktree of {show(ref)} is at "
             f"{show(str(path))}. Do each FAILED step by hand.")
        return 1
    emit(f"RESULT: CREATED. The worktree of {show(ref)} is at {show(str(path))}.")
    return 0


def changes(path, *extra):
    """The status entries of a worktree, as git status --porcelain prints them, without the NUL ends."""
    out = git(path, "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=normal",
              "--ignore-submodules=none", *extra)
    return [entry for entry in out.split("\0") if entry]


def hidden_files(path):
    """The tracked files of a worktree with the flag skip-worktree or assume-unchanged that are in the folder.

    git status reports no change of such a file, so a removal can delete a change with no other copy.
    """
    entries = [entry for entry in git(path, "ls-files", "-v", "-z").split("\0") if entry]
    return [entry[2:] for entry in entries
            if (entry[0] == "S" or entry[0].islower()) and os.path.lexists(os.path.join(str(path), entry[2:]))]


def inner_git_entries(path):
    """Find nested repositories and unreadable folders, relative to the worktree.

    Git status can miss a repository even in a tracked folder.
    """
    found, unread = [], []

    def relative(folder):
        return Path(os.path.relpath(folder, str(path))).as_posix()

    def cannot_read(error):
        unread.append(relative(error.filename or path))

    def is_link(name):
        # os.walk follows a Windows junction, so skip each link and each junction here.
        try:
            info = os.lstat(name)
        except OSError as error:
            cannot_read(error)
            return True
        junction = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)  # Only Windows has this tag.
        return stat.S_ISLNK(info.st_mode) or getattr(info, "st_reparse_tag", 0) == junction

    for top, dirs, files in os.walk(path, onerror=cannot_read):
        # Only the root .git file belongs to this worktree.
        if Path(top) == path and ".git" in files:
            files.remove(".git")
        nested = any(name.casefold() == ".git" for name in dirs + files)
        bare = {"objects", "refs"} <= set(dirs) and ("HEAD" in files or "config" in files)
        if nested or bare:
            found.append(relative(top))
            dirs.clear()
        dirs[:] = [name for name in dirs if not is_link(os.path.join(top, name))]
    return found, unread


def prove_merge(repo, ref, method, head, merged, target):
    """Compare the supplied merge record with the fetched history and the current remote refs."""
    check_branch(repo, ref, "the source")
    check_branch(repo, target, "the target")
    if method not in ("merge", "squash") or ref == target:
        raise Refused("give a merge or squash and two different branches")
    if not all(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", oid) for oid in (head, merged)):
        raise Refused("give both full commit IDs from the merge record")
    source = f"refs/heads/{ref}"
    base = f"refs/heads/{target}"
    tip = git(repo.root, "show-ref", "--hash", "--verify", f"refs/remotes/{REMOTE}/{target}").strip()
    remote = git(repo.root, "ls-remote", "--symref", REMOTE, "HEAD", source, base).splitlines()
    defaults = [line.partition("\t")[0] for line in remote if line.startswith("ref: ") and line.endswith("\tHEAD")]
    if len(defaults) != 1 or not defaults[0].startswith("ref: refs/heads/") or defaults[0] == f"ref: {source}":
        raise Refused("the default branch is unknown or matches the source")
    if [line for line in remote if line.endswith("\t" + base)] != [f"{tip}\t{base}"]:
        raise Refused("the remote target differs from the fetched target")
    if [line for line in remote if line.endswith("\t" + source)] not in ([], [f"{head}\t{source}"]):
        raise Refused("the remote branch differs from the merged head")
    if git_result(repo.root, "--no-replace-objects", "merge-base", "--is-ancestor", merged, tip)[0]:
        raise Refused("cannot prove that the target contains the merge commit")
    record = git(repo.root, "--no-replace-objects", "log", "--no-show-signature", "-1",
                 "--format=%H %T %P", merged).split()
    if len(record) < 3 or record[0] != merged or record[3:] != ([head] if method == "merge" else []):
        raise Refused("the parents differ from the merge record")
    _, expected, first_parent, *_ = record
    with tempfile.TemporaryDirectory() as objects:
        store = {"GIT_OBJECT_DIRECTORY": objects, "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(repo.common / "objects")}
        code, tree, err = git_result(repo.root, "--no-replace-objects", "merge-tree", "--write-tree",
                                     first_parent, head, environment=store)
    if code or tree.splitlines() != [expected]:
        raise Refused(f"cannot reproduce the merge tree from the first parent and head. {err}")
    if git(repo.root, "show-ref", "--hash", "--verify", source).strip() != head:
        raise Refused("the local branch differs from the merged head")


def refuse_pending_branch(repo, ref):
    """A detached worktree can still use a branch during a bisect or a rebase."""
    linked = repo.common / "worktrees"
    branch = f"refs/heads/{ref}"
    try:
        folders = [repo.common]
        if "worktrees" in os.listdir(repo.common):
            folders.extend(linked.iterdir())
        for folder in folders:
            entries = set(os.listdir(folder))
            if entries.intersection({"BISECT_LOG", "BISECT_START"}):
                start = (folder / "BISECT_START").read_text(encoding="utf-8").rstrip("\n")
                if not start or start in (ref, branch):
                    raise Refused("a bisect may still use this branch")
            for backend in {"rebase-apply", "rebase-merge"}.intersection(entries):
                state = folder / backend
                files = set(os.listdir(state))
                if backend == "rebase-apply" and "applying" in files and "head-name" not in files:
                    continue
                name = (state / "head-name").read_text(encoding="utf-8").rstrip("\n")
                if name.startswith("refs/heads/"):
                    check_branch(repo, name[len("refs/heads/"):], "the branch of a rebase")
                elif name != "detached HEAD":
                    raise Refused("cannot identify the branch of a rebase in progress")
                if name == branch:
                    raise Refused("a rebase still uses this branch")
                if "update-refs" in files:
                    # Each update holds the ref and two object IDs on separate lines.
                    lines = (state / "update-refs").read_text(encoding="utf-8").splitlines()
                    if len(lines) % 3 or not all(line.startswith("refs/") for line in lines[::3]):
                        raise Refused("incomplete rebase updates")
                    if branch in lines[::3]:
                        raise Refused("a rebase plans to update this branch")
    except (OSError, UnicodeError) as error:
        raise Refused(f"cannot read the bisect or rebase state. {error}") from error


def prove(repo, args):
    prove_merge(repo, args.ref, args.method, args.head, args.merge, args.target)
    path = repo.path_of(args.ref)
    if os.path.lexists(path) or any(entry.branch == f"refs/heads/{args.ref}" or norm(entry.path) == norm(path)
                                    for entry in repo.entries()):
        raise Refused("a worktree still uses the branch or its path remains")
    refuse_pending_branch(repo, args.ref)
    emit(f"RESULT: PROVED. {args.head} matches {args.merge}. The branch stays.")
    return 0


def merged_worktree(repo, path, ref, head):
    branch = f"refs/heads/{ref}"
    matches = [item for item in repo.entries() if item.branch == branch or norm(item.path) == norm(path)]
    if (len(matches) != 1 or matches[0].branch != branch or matches[0].head != head
            or matches[0].path != path or not path.is_dir() or path.resolve() != path
            or matches[0].locked is not None or matches[0].prunable is not None):
        raise Refused("expected one unlocked worktree at the original path with the merged branch and head")
    metadata = Path(git(path, "rev-parse", "--absolute-git-dir").rstrip("\n"))
    if (not inside(metadata, repo.common / "worktrees") or git(path, "symbolic-ref", "HEAD").strip() != branch
            or git(path, "rev-parse", "--verify", "HEAD").strip() != head):
        raise Refused("the worktree no longer belongs to this branch")
    pending = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_START", "sequencer",
               "rebase-merge", "rebase-apply", "index.lock")
    if any(os.path.lexists(metadata / name) for name in pending):
        raise Refused("a git operation is in progress")


def remove(repo, args):
    emit("MODE REMOVE APPLY" if args.apply else "MODE REMOVE PLAN: nothing changes")
    emit(f"REPO {show(str(repo.root))}")
    ref = args.ref
    check_branch(repo, ref, "the branch")
    path = repo.path_of(ref)
    emit(f"REF {show(ref)}")
    emit(f"PATH {show(str(path))}", whole=True)
    entry = repo.entry_at(path)
    if entry is None:
        if os.path.lexists(str(path)):
            raise Refused("git does not list this folder as a worktree. The script does not delete it")
        raise Refused("no worktree is at this path")
    branch = entry.branch[len("refs/heads/"):] if entry.branch and entry.branch.startswith("refs/heads/") else None
    emit(f"BRANCH {show(branch) if branch else 'none (detached HEAD)'}")
    emit(f"HEAD {short(entry.head)}")
    if args.merged:
        prove_merge(repo, ref, *args.merged)
        merged_worktree(repo, path, ref, args.merged[1])
    refusals = []
    if entry.locked is not None:
        refusals.append(f"the worktree is locked ({show(entry.locked) or 'no reason'}). Run git worktree unlock first")
    loose = loose_commits(repo, entry)
    if loose:
        refusals.append(f"the detached HEAD {short(entry.head)} has commits that no branch, tag, or remote branch "
                        f"holds: {loose}. Keep them first: git branch <name> {short(entry.head)}")
    listed_inside = set()
    for other in repo.entries():
        if inside(other.path, path) and os.path.lexists(str(other.path)):
            listed_inside.add(norm(other.path))
            refusals.append(f"the worktree {show(str(other.path))} is inside this worktree. Remove it first")
    if not path.is_dir():
        emit("FOLDER missing. git still lists the worktree")
    else:
        if norm(os.getcwd()) == norm(path) or inside(os.getcwd(), path):
            refusals.append(f"the current folder is inside the worktree. Change to {show(str(repo.root))} first")
        changed = changes(path)
        emit_all("CHANGED", changed)
        if changed:
            refusals.append(f"the worktree has changes or untracked files: {len(changed)}. "
                            "Commit them, or move them out, first")
        hidden = hidden_files(path)
        emit_all("HIDDEN", hidden)
        if hidden:
            refusals.append("git status does not report a change of the files with the flag skip-worktree or "
                            f"assume-unchanged: {len(hidden)}. Look at each HIDDEN file. Then remove the flag: "
                            "git update-index --no-skip-worktree --no-assume-unchanged <file>")
        ignored = [entry[3:] for entry in changes(path, "--ignored=matching") if entry.startswith("!! ")]
        emit_all("IGNORED", ignored)
        if args.merged and ignored:
            refusals.append("move the ignored files out before cleanup after a merge")
        found, unread = inner_git_entries(path)
        for folder in [folder for folder in found if norm(path / folder) not in listed_inside][:MAX_PATHS]:
            refusals.append(f"the folder {show(folder)} is a git repository or a worktree inside this worktree. "
                            "Move it out first")
        for folder in unread[:MAX_PATHS]:
            refusals.append(f"the script cannot read the folder {show(folder)}, so it cannot look for a git "
                            "repository in it. Look at it first")
    for reason in refusals:
        emit(f"REFUSED: {reason}")
    if refusals:
        emit("RESULT: REFUSED. Nothing changed. Each REFUSED line gives a reason.")
        return 3
    emit(f"STEP git worktree remove {show(str(path))}")
    if not args.apply:
        emit("RESULT: READY. Nothing changed. Run again with the same arguments and --apply.")
        return 0
    if args.merged:
        if changes(path, "--ignored=matching") or hidden_files(path) or any(inner_git_entries(path)):
            raise Refused("the worktree changed during inspection. Read the removal plan again")
        merged_worktree(repo, path, ref, args.merged[1])
    code, _, err = git_result(repo.root, "worktree", "remove", str(path))
    if code != 0:
        emit(f"FAILED git worktree remove: {err}")
        report_left(repo, path)
        emit("RESULT: FAILED. Read the LEFT lines.")
        return 1
    kept = "git no longer lists the worktree, but its folder is still there. Read the LEFT line. " if os.path.lexists(str(path)) else ""
    if kept:
        emit(f"LEFT folder {show(str(path))}. git did not delete it, for example because a junction is in it")
    else:
        emit(f"REMOVED {show(str(path))}")
    if branch:
        emit(f"RESULT: REMOVED. {kept}The branch {show(branch)} and its commits stay.")
    else:
        emit(f"RESULT: REMOVED. {kept}The worktree had no branch. Another ref holds its commit {short(entry.head)}.")
    return 0


def prune(repo, args):
    emit("MODE PRUNE APPLY" if args.apply else "MODE PRUNE PLAN: nothing changes")
    emit(f"REPO {show(str(repo.root))}")
    stale = [entry for entry in repo.entries() if entry.prunable is not None]
    emit_all("PRUNE", [f"{entry.path} ({entry.prunable or 'no reason'})" for entry in stale])
    outside = [entry for entry in stale if not inside(entry.path, repo.folder)]
    if not stale:
        emit("RESULT: NOTHING TO PRUNE. Nothing changed.")
        return 0
    for entry in outside[:MAX_PATHS]:
        emit(f"REFUSED: the entry {show(str(entry.path))} is outside {EXCLUDE_LINE}")
    if len(outside) > MAX_PATHS:
        emit(f"REFUSED: {len(outside) - MAX_PATHS} more entries are outside {EXCLUDE_LINE}")
    loose = [entry for entry in stale if loose_commits(repo, entry)]
    for entry in loose[:MAX_PATHS]:
        emit(f"REFUSED: the detached HEAD {short(entry.head)} has commits that no branch, tag, or remote branch holds. "
             f"Keep them first: git branch <name> {short(entry.head)}. The entry is {show(str(entry.path))}", whole=True)
    if outside or loose:
        emit("RESULT: REFUSED. Nothing changed. Each REFUSED line gives a reason.")
        return 3
    emit("STEP git worktree prune")
    if not args.apply:
        emit("RESULT: READY. Nothing changed. Run again with the same arguments and --apply.")
        return 0
    code, _, err = git_result(repo.root, "worktree", "prune")
    if code != 0:
        emit(f"FAILED git worktree prune: {err}")
        emit("RESULT: FAILED.")
        return 1
    try:
        listed = {norm(entry.path) for entry in repo.entries()}
        left = [entry for entry in stale if norm(entry.path) in listed]
    except Stop as error:
        emit(f"FAILED the check after the prune: {error}")
        emit("RESULT: FAILED.")
        return 1
    emit_all("LEFT worktree", [str(entry.path) for entry in left])
    if left:
        emit("RESULT: FAILED. git still lists each LEFT worktree.")
        return 1
    emit(f"RESULT: PRUNED. Worktrees that git no longer lists: {len(stale)}.")
    return 0


def check_git():
    if shutil.which("git") is None:
        raise Stop("git not found")
    found = re.search(r"(\d+)\.(\d+)", git(".", "version"))
    if found is None or (int(found.group(1)), int(found.group(2))) < MIN_GIT:
        raise Stop(f"git {MIN_GIT[0]}.{MIN_GIT[1]} or later is needed")


def parse_args(argv):
    common = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    common.add_argument("--repo", default=".", metavar="PATH",
                        help="a folder of the repository (default: the current folder)")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    commands = parser.add_subparsers(dest="command")
    commands.required = True
    make = commands.add_parser("create", parents=[common], allow_abbrev=False,
                               help="make the worktree of a branch and bootstrap it")
    make.add_argument("ref", metavar="BRANCH", help="the full branch name, for example feature/tasks/123-add-export")
    make.add_argument("--base", metavar="BRANCH",
                      help="the base branch of a new branch (default: the branch of origin/HEAD)")
    make.add_argument("--add-exclude", action="store_true",
                      help="if no root .gitignore rule ignores .worktrees/, add it to the root .gitignore")
    make.add_argument("--plan", action="store_true", help="print the plan only, and change nothing")
    proof = commands.add_parser("prove", parents=[common], allow_abbrev=False,
                                help="prove a merge for a branch outside all worktrees. Delete nothing")
    proof.add_argument("ref", metavar="BRANCH")
    proof.add_argument("method", choices=("squash", "merge"))
    proof.add_argument("head", metavar="HEAD")
    proof.add_argument("merge", metavar="MERGE")
    proof.add_argument("target", metavar="TARGET")
    drop = commands.add_parser("remove", parents=[common], allow_abbrev=False,
                               help="remove the worktree of a branch. Without --apply, print the plan only")
    drop.add_argument("ref", metavar="BRANCH", help="the full branch name of the worktree")
    drop.add_argument("--merged", nargs=4, metavar=("METHOD", "HEAD", "MERGE", "TARGET"),
                      help="require the merge proof and an exact match of the worktree")
    drop.add_argument("--apply", action="store_true", help="remove. Without it, the script prints the plan only.")
    clean = commands.add_parser("prune", parents=[common], allow_abbrev=False,
                                help="prune the git data of worktrees whose folder is gone. "
                                     "Without --apply, print the plan only")
    clean.add_argument("--apply", action="store_true", help="prune. Without it, the script prints the plan only.")
    return parser.parse_args(argv)


def execute(args):
    """Run the subcommand. Return the exit code."""
    try:
        check_git()
        repo = Repo(Path(args.repo))
        return {"create": create, "remove": remove, "prove": prove, "prune": prune}[args.command](repo, args)
    except Stop as error:
        print(f"error: {error}"[:LINE_CHARS], file=sys.stderr)
        return 2
    except Refused as error:
        emit(f"REFUSED: {error}")
        emit("RESULT: REFUSED. Nothing changed.")
        return 3


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace", line_buffering=True)
    return execute(parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
