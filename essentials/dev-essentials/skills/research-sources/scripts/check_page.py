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


def validate(page, expected, roots):
    seen = Counter()
    for key, _point, verdict, evidence in rows(page):
        key = key.strip("`")
        seen[key] += 1
        verdict = verdict.strip("`")
        if verdict not in VERDICTS:
            yield f"{key}: unknown verdict"
        refs = [(name, line, end) for name, line, end in REFERENCE.findall(evidence)
                if "://" not in name and (verdict == "already there" or "/" in name
                                          or "\\" in name or Path(name).suffix)]
        verified = False
        warnings = []
        for name, line, end in refs:
            path = Path(name)
            if path.anchor or ".." in path.parts:
                warnings.append(f"{key}: expected a relative project path for {name}")
                continue
            for root in roots:
                target = root / path
                if (root in target.resolve().parents and target.is_file()
                        and 1 <= int(line) <= int(end or line) <= len(target.read_bytes().splitlines())):
                    verified = True
                    break
            else:
                warnings.append(f"{key}: missing file or line {name}:{line}")
        if verdict == "already there" and not verified:
            yield f"{key}: cite a local `path:line`"
        for warning in warnings:
            print(f"Review manually: {warning}", file=sys.stderr)
    for key in sorted(set(expected) | seen.keys()):
        if key not in expected:
            yield f"{key}: unexpected point"
        elif seen[key] != 1:
            yield f"{key}: expected one row, found {seen[key]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("page", type=Path)
    parser.add_argument("ids", nargs="+", help="IDs from the inventory before the verdicts")
    parser.add_argument("--root", type=Path, action="append", help="Project root for citations. Repeat as needed.")
    args = parser.parse_args()
    if len(set(args.ids)) != len(args.ids):
        parser.error("The inventory repeats an ID")
    try:
        roots = [path.resolve() for path in args.root or [Path.cwd()]]
        problems = list(validate(args.page.read_text(encoding="utf-8-sig"), set(args.ids), roots))
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"{len(args.ids)} points. Review the claims and measurements against their sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
