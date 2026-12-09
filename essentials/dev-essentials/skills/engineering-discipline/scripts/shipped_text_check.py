#!/usr/bin/env python3
"""Find references to pipeline files in the text that ships. Uses only the standard library.

Rule 3 of the engineering-discipline skill keeps the files of a pipeline out of
shipped code, docs, and commit messages. This script searches for the texts of
that rule. It only reports. The agent judges each hit, because a text such as
"Stage 2" is a real word in some projects.

Input: a unified diff on stdin, for example the output of
`git diff --cached -U0`. The script reads only the added lines. It skips each
file inside a folder of --notes-root, because such a file never ships. Run it
from the root of the repository, because git gives the paths of a diff from
there. Each --message-file is a text that ships with no diff, for example a
commit message. The script reads each line of it. With --no-diff, it reads no
stdin, for example to check only a PR description.

Rules:
  notes-path         the path of a folder of --notes-root
  section-sign       the character §, as in §7d
  pipeline-file      scenario-coverage-gap or pipeline-state.json
  stage-name         Stage and a number, as in Stage 3
  resolved-question  Resolved Q, as in Resolved Question #5

Output on stdout: one line for each hit, at most 100 lines, then one RESULT line:
  FILE:LINE: RULE: TEXT
  MORE: <n> hits not shown
  RESULT: CLEAN | RESULT: HITS <n>
TEXT is the line with its outer spaces removed, cut at 160 characters.

Exit codes: 0 = no hit, 1 = at least one hit, 2 = usage error or a file that
cannot be read.

Known limits: the script reads only the prefix b/ of a diff path, so a diff
with other prefixes (diff.mnemonicPrefix) gives the path with its prefix. The
match of a folder path is exact in case.

Example:
  git diff --cached -U0 | python3 -I shipped_text_check.py --notes-root ~/claude-notes/app/main --message-file msg.txt
"""
import argparse
import os
import re
import sys
from pathlib import Path

MAX_HITS = 100
MAX_TEXT = 160
FIXED_RULES = (
    ("section-sign", re.compile("§")),
    ("pipeline-file", re.compile(r"scenario-coverage-gap|pipeline-state\.json")),
    ("stage-name", re.compile(r"\bStage[ \t]+\d")),
    ("resolved-question", re.compile(r"\bResolved Q")),
)
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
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
        if not expanded:
            fail(f"--notes-root {given!r} names no folder")
        forms = {slashes(given), expanded}
        home = slashes(os.path.expanduser("~"))
        if home and expanded.startswith(home + "/"):
            forms.add("~" + expanded[len(home):])
        self.pattern = re.compile("|".join(self.form_pattern(form) for form in sorted(forms, key=len, reverse=True)))
        self.prefix = self.diff_prefix(expanded, cwd)

    @staticmethod
    def form_pattern(form):
        """A form of the path matches with either slash. A form with no slash must end with one, so a plain word does not match."""
        body = "[/\\\\]".join(re.escape(part) for part in form.split("/"))
        end = f"(?!{NAME_CHAR})" if "/" in form.strip("/") else "[/\\\\]"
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
    """The names of the rules that the text breaks, at most once each."""
    names = ["notes-path"] if any(root.pattern.search(text) for root in roots) else []
    return names + [name for name, pattern in FIXED_RULES if pattern.search(text)]


def short(text):
    text = text.strip()
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT - 3] + "..."


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Find references to pipeline files in a unified diff on stdin and in message files.",
        epilog="Exit codes: 0 = no hit, 1 = at least one hit, 2 = usage error or a file that cannot be read.",
    )
    parser.add_argument("--notes-root", action="append", default=[], metavar="PATH",
                        help="a folder whose files never ship, such as the notes folder or the artifacts folder of a "
                             "pipeline. The script reports its path in an added line and skips the files in it. Repeat it "
                             "for more folders.")
    parser.add_argument("--message-file", action="append", default=[], metavar="PATH",
                        help="a file of text that ships with no diff, such as a commit message or a PR description. "
                             "Repeat it for more files.")
    parser.add_argument("--no-diff", action="store_true", help="read no diff from stdin, only the message files.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args.no_diff and (sys.stdin is None or sys.stdin.isatty()):
        fail("pipe a unified diff to stdin, for example: git diff --cached -U0 | python3 -I shipped_text_check.py")
    cwd = Path.cwd().resolve()
    roots = [NotesRoot(given, cwd) for given in args.notes_root]
    messages = []
    for name in args.message_file:
        try:
            messages.append((name, Path(name).read_bytes().decode("utf-8", "replace")))
        except OSError as error:
            fail(f"cannot read --message-file {name!r}: {error.strerror}")
    diff = "" if args.no_diff else sys.stdin.buffer.read().decode("utf-8", "replace")

    hits = []
    for path, number, text in added_lines(lines_of(diff)):
        if path is not None and not any(root.holds(path) for root in roots):
            hits += [(path, number, rule, text) for rule in rules_hit(text, roots)]
    for name, text in messages:
        for number, line in enumerate(lines_of(text), 1):
            hits += [(name, number, rule, line) for rule in rules_hit(line, roots)]

    for path, number, rule, text in hits[:MAX_HITS]:
        print(f"{path}:{number}: {rule}: {short(text)}")
    if len(hits) > MAX_HITS:
        print(f"MORE: {len(hits) - MAX_HITS} hits not shown")
    print(f"RESULT: HITS {len(hits)}" if hits else "RESULT: CLEAN")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
