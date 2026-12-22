"""Compare UTF-8 bytes at two Git revisions. The listing counts descriptions and when_to_use."""
import argparse
import io
import json
import re
import subprocess
import tarfile
from pathlib import PurePosixPath

import yaml


def snapshot(revision):
    archive = subprocess.check_output(["git", "-c", "core.autocrlf=false", "archive", "--format=tar", revision])
    listing = 0
    skills = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
        catalog = json.load(tree.extractfile(".claude-plugin/marketplace.json"))
        roots = {PurePosixPath(plugin["source"]) for plugin in catalog["plugins"]}
        for member in tree:
            path = PurePosixPath(member.name)
            if not member.isfile() or not any(root in path.parents for root in roots):
                continue
            skill = path.match("skills/*/SKILL.md") and path.parents[2] in roots
            if not skill and not (path.parent.name in ("commands", "agents") and
                                  path.suffix == ".md" and path.parents[1] in roots):
                continue
            content = tree.extractfile(member).read()
            front = next(yaml.safe_load_all(content))
            listing += sum(len(front.get(key, "").encode()) for key in ("description", "when_to_use"))
            if skill:
                skills[str(path.parent)] = content
    return listing, skills


def report(base, head):
    before, old = snapshot(base)
    after, new = snapshot(head)
    print("### Agent text in bytes\n")
    print("The listing sums description and when_to_use fields for skills, commands and agents.")
    print("Skill rows measure SKILL.md, including its front matter.\n")
    print("| Text | Base | Head | Change |")
    print("| --- | ---: | ---: | ---: |")
    print(f"| Listing | {before} | {after} | {after - before:+} |")
    for name in sorted(old.keys() | new.keys()):
        if old.get(name) != new.get(name):
            left, right = len(old.get(name, b"")), len(new.get(name, b""))
            label = re.sub(r"[^a-zA-Z0-9._/-]", "?", name)
            print(f"| {label} | {left} | {right} | {right - left:+} |")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head", nargs="?", default="HEAD")
    args = parser.parse_args()
    report(args.base, args.head)
