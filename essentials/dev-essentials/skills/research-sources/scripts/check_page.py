"""Compare a source page with point IDs from the reader's inventory."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

HEADER = ["ID", "Point", "Verdict", "Place or reason"]
VERDICTS = {"already there", "no change", "candidate"}
REFERENCE = re.compile(r"`([^`\n]+):([0-9]+)(?:-([0-9]+))?`")


def rows(text):
    table = False
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if fence:
            if line.startswith(fence):
                fence = None
            continue
        if line.startswith(("```", "~~~")):
            fence = line[:3]
        if not line.startswith("|"):
            table = False
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1] if line.endswith("|") else line[1:])]
        if cells == HEADER:
            table = True
        elif table and not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            if len(cells) != 4 or not all(cells):
                raise ValueError(f"Expected four nonempty cells on line {number}")
            yield cells


def validate(page, expected, root):
    seen = Counter()
    for key, point, verdict, evidence in rows(page):
        key = key.strip("`")
        seen[key] += 1
        verdict = verdict.strip("`")
        if verdict not in VERDICTS:
            yield f"{key}: unknown verdict"
        refs = [(name, line, end) for name, line, end in REFERENCE.findall(evidence)
                if "://" not in name and (verdict == "already there" or "/" in name
                                          or "\\" in name or Path(name).suffix)]
        if verdict == "already there" and not refs:
            yield f"{key}: cite a local `path:line`"
        for name, line, end in refs:
            path = Path(name)
            if path.anchor or ".." in path.parts:
                yield f"{key}: expected a relative project path"
                continue
            target = root / path
            if (root not in target.resolve().parents or not target.is_file()
                    or not 1 <= int(line) <= int(end or line) <= len(target.read_bytes().splitlines())):
                yield f"{key}: missing file or line {name}:{line}"
    for key in sorted(set(expected) | seen.keys()):
        if key not in expected:
            yield f"{key}: unexpected point"
        elif seen[key] != 1:
            yield f"{key}: expected one row, found {seen[key]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("page", type=Path)
    parser.add_argument("ids", nargs="+", help="IDs from the inventory before the verdicts")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root for local citations")
    args = parser.parse_args()
    if len(set(args.ids)) != len(args.ids):
        parser.error("The inventory repeats an ID")
    try:
        problems = list(validate(args.page.read_text(encoding="utf-8-sig"), set(args.ids), args.root.resolve()))
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"{len(args.ids)} points. Review the claims and measurements against their sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
