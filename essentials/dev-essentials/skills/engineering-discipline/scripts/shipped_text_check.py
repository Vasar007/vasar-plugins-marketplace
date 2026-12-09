#!/usr/bin/env python3
"""Find references to pipeline files in the text that ships. Uses only the standard library.

Rule 3 of the engineering-discipline skill keeps the files of a pipeline out of
shipped code, docs, and commit messages. This script searches for the texts of
that rule. It only reports. The agent judges each hit, because a text such as
"Stage 2" is a real word in some projects.

Input: a unified diff on stdin, for example the output of
`git diff --cached -U0 --no-color --no-ext-diff`. The script reads only the
added lines. It skips each file inside a folder of --notes-root, because such a
file never ships. Run it from the root of the repository, because git gives the
paths of a diff from there. Each --message-file is a UTF-8 text that ships with
no diff, for example a commit message. The script reads each line of it. With
--no-diff, it reads no stdin, for example to check only a PR description.

Rules:
  notes-path         the path of a folder of --notes-root
  section-sign       the character §, as in §7d
  pipeline-file      scenario-coverage-gap or pipeline-state.json
  stage-name         Stage and a number, as in Stage 3
  resolved-question  Resolved Q, as in Resolved Question #5

The script searches for the path of a folder in the form that the option
gives, in the expanded form, in the ~ form of a folder in the home folder, and
as a path from the current folder. On Windows, it also searches for the Git
Bash form /c/... of a path on a drive.

Output on stdout: NOTE lines, one line for each hit, then one RESULT line:
  NOTE: <a fact that limits the search>
  FILE:LINE: RULE: TEXT
  MORE: <n> hits not shown
  RESULT: CLEAN | RESULT: HITS <n>
TEXT is the line with its outer spaces removed. A line of more than 160
characters is cut around its first match. The script prints at most 100 hit
lines and about 20000 characters of them.

Exit codes: 0 = no hit, 1 = at least one hit, 2 = usage error, text on stdin
that is no unified diff, or a file that cannot be read.

Known limits: the script reads only the prefix b/ of a diff path, so a diff
with other prefixes (diff.mnemonicPrefix) gives the path with its prefix. The
match of a folder path is exact in case. A folder outside the current folder
matches only in its full forms, not in a shorter form such as tasks/7/plan.md.

Example, with the commit message in a file outside the repository:
  git diff --cached -U0 --no-color --no-ext-diff | python3 -I shipped_text_check.py \\
      --notes-root ~/claude-notes/app/main --message-file /tmp/commit-msg.txt
"""
import argparse
import os
import re
import sys
from pathlib import Path

MAX_HITS = 100
MAX_CHARS = 20000
MAX_TEXT = 160
FIXED_RULES = (
    ("section-sign", re.compile("§")),
    ("pipeline-file", re.compile(r"scenario-coverage-gap|pipeline-state\.json")),
    ("stage-name", re.compile(r"\bStage[ \t]+\d")),
    ("resolved-question", re.compile(r"\bResolved Q")),
)
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
DIFF_HEADER = re.compile(r"^(?:diff --git |--- |\+\+\+ )", re.MULTILINE)
DRIVE = re.compile(r"^([A-Za-z]):/")
ESCAPES = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}
NAME_CHAR = r"[\w.-]"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)


def slashes(path):
    """The path with forward slashes, with no ./ at its start and no slash at its end."""
    path = path.replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path.rstrip("/")


class NotesRoot:
    """One folder whose files never ship: its text forms for the search, and its prefix in the paths of a diff."""

    def __init__(self, given, cwd):
        expanded = slashes(os.path.expanduser(given))
        if not expanded or expanded == ".":
            fail(f"--notes-root {given!r} names no folder")
        self.prefix = self.diff_prefix(expanded, cwd)
        forms = {slashes(given), expanded}
        if self.prefix and self.prefix != "." and not self.prefix.startswith(".."):
            forms.add(self.prefix)
        drive = DRIVE.match(expanded)
        if drive:
            forms.add(f"/{drive.group(1).lower()}/{expanded[3:]}")
        home = slashes(os.path.expanduser("~"))
        if home and expanded.startswith(home + "/"):
            forms.add("~" + expanded[len(home):])
        self.pattern = re.compile("|".join(self.form_pattern(form) for form in sorted(forms)))

    @staticmethod
    def form_pattern(form):
        """A form of the path matches with either slash, also before the full stop of a sentence.

        A form with no slash must end with one, so a plain word does not match.
        """
        body = "[/\\\\]".join(re.escape(part) for part in form.split("/"))
        end = r"(?![\w-]|\.[\w-])" if "/" in form.strip("/") else "[/\\\\]"
        return f"(?<!{NAME_CHAR}){body}{end}"

    @staticmethod
    def diff_prefix(expanded, cwd):
        """The folder as a path from cwd, or None on another drive. A folder outside cwd starts with ../, so no path of a diff is in it."""
        if not os.path.isabs(expanded):
            return expanded
        try:
            return slashes(os.path.relpath(Path(expanded).resolve(), cwd))
        except ValueError:
            return None

    def holds(self, path):
        return self.prefix is not None and (path == self.prefix or path.startswith(self.prefix + "/"))


def unquote(name):
    """A path that git wrote in C quotes, with octal escapes for bytes, as plain text."""
    if len(name) < 2 or name[0] != '"' or name[-1] != '"':
        return name
    body, out, i = name[1:-1], bytearray(), 0
    while i < len(body):
        char = body[i]
        if char == "\\" and re.match(r"[0-7]{3}", body[i + 1:i + 4]):
            out.append(int(body[i + 1:i + 4], 8) & 0xFF)
            i += 4
        elif char == "\\" and body[i + 1:i + 2] in ESCAPES:
            out.append(ESCAPES[body[i + 1]])
            i += 2
        else:
            out += char.encode("utf-8")
            i += 1
    return out.decode("utf-8", "replace")


def diff_path(header):
    """The path of a '+++ ' line, or None for a deleted file."""
    name = unquote(header[4:].rstrip("\t"))
    if name == "/dev/null":
        return None
    return name[2:] if name.startswith("b/") else name


def added_lines(lines):
    """Yield (path, line number, text) for each added line of a unified diff.

    A hunk header gives the count of its old and new lines, so a content line that starts with '+++ ' is no file header.
    """
    path, number, old_left, new_left = None, 0, 0, 0
    for line in lines:
        if old_left > 0 or new_left > 0:
            if line.startswith("+"):
                yield path, number, line[1:]
                number, new_left = number + 1, new_left - 1
                continue
            if line.startswith("-"):
                old_left -= 1
                continue
            if line.startswith(" ") or line == "":
                number, old_left, new_left = number + 1, old_left - 1, new_left - 1
                continue
            if line.startswith("\\"):
                continue
            old_left = new_left = 0
        if line.startswith("+++ "):
            path = diff_path(line)
        elif line.startswith("@@ "):
            match = HUNK.match(line)
            if match:
                old_count, start, new_count = match.groups()
                old_left = 1 if old_count is None else int(old_count)
                new_left = 1 if new_count is None else int(new_count)
                number = int(start)


def lines_of(text):
    """The lines of a text. Only a line feed ends a line, so a form feed or U+2028 in a line keeps the count of a hunk."""
    lines = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
    return lines[:-1] if lines and lines[-1] == "" else lines


def rules_hit(text, roots):
    """Yield (rule name, position of the first match) for each rule that the text breaks."""
    starts = [match.start() for match in (root.pattern.search(text) for root in roots) if match]
    if starts:
        yield "notes-path", min(starts)
    for name, pattern in FIXED_RULES:
        match = pattern.search(text)
        if match:
            yield name, match.start()


def short(text, at):
    """The text, cut to MAX_TEXT characters around position at. Each cut end shows as three dots."""
    if len(text) <= MAX_TEXT:
        return text
    start = max(0, min(at - MAX_TEXT // 4, len(text) - MAX_TEXT))
    head = "..." if start else ""
    tail = "..." if start + MAX_TEXT < len(text) else ""
    return head + text[start + len(head):start + MAX_TEXT - len(tail)] + tail


def hits_of(name, number, text, roots):
    text = text.strip()
    return [(name, number, rule, short(text, at)) for rule, at in rules_hit(text, roots)]


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--notes-root", action="append", default=[], metavar="PATH",
                        help="a folder whose files never ship, such as the notes folder or the artifacts folder of a "
                             "pipeline. The script reports its path in an added line and skips the files in it. Repeat it "
                             "for more folders.")
    parser.add_argument("--message-file", action="append", default=[], metavar="PATH",
                        help="a UTF-8 file of text that ships with no diff, such as a commit message or a PR "
                             "description. Repeat it for more files.")
    parser.add_argument("--no-diff", action="store_true", help="read no diff from stdin, only the message files.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args.no_diff and (sys.stdin is None or sys.stdin.isatty()):
        fail("pipe a unified diff to stdin, for example: git diff --cached -U0 --no-color --no-ext-diff | "
             "python3 -I shipped_text_check.py")
    cwd = Path.cwd().resolve()
    roots = [NotesRoot(given, cwd) for given in args.notes_root]
    messages = []
    for name in args.message_file:
        try:
            messages.append((name, Path(name).read_bytes().decode("utf-8", "replace")))
        except OSError as error:
            fail(f"cannot read --message-file {name!r}: {error.strerror}")
    diff = "" if args.no_diff else sys.stdin.buffer.read().decode("utf-8", "replace")
    if diff.strip() and not DIFF_HEADER.search(diff):
        fail("stdin is not a unified diff. Pipe the output of: git diff --cached -U0 --no-color --no-ext-diff")

    if not args.no_diff and not diff.strip():
        print("NOTE: the diff on stdin is empty. If the commit has changes, stage them first.")
    if not roots:
        print("NOTE: no --notes-root, so the script does not search for the path of a notes folder.")
    hits = []
    for path, number, text in added_lines(lines_of(diff)):
        if path is not None and not any(root.holds(path) for root in roots):
            hits += hits_of(path, number, text, roots)
    for name, text in messages:
        for number, line in enumerate(lines_of(text), 1):
            hits += hits_of(name, number, line, roots)

    shown = used = 0
    for path, number, rule, text in hits:
        line = f"{path}:{number}: {rule}: {text}"
        if shown == MAX_HITS or used + len(line) > MAX_CHARS:
            break
        print(line)
        shown, used = shown + 1, used + len(line) + 1
    if shown < len(hits):
        print(f"MORE: {len(hits) - shown} hits not shown")
    print(f"RESULT: HITS {len(hits)}" if hits else "RESULT: CLEAN")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
