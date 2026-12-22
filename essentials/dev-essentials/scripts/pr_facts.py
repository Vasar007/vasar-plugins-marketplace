"""Read the facts for a merge or collect review threads. Never merge or post."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

THREAD = "id isResolved isOutdated path line startLine originalLine originalStartLine"
COMMENT = "id databaseId author { login } url body"
REVIEW = "id author { login } state submittedAt"
CHECK = """__typename
... on CheckRun { id name status conclusion }
... on StatusContext { id context state }"""
PAGE = "totalCount pageInfo { hasNextPage endCursor }"


def run(*args):
    executable = args[0]
    if os.name == "nt":
        for directory in os.get_exec_path():
            if not os.path.isabs(directory):
                continue
            candidate = shutil.which(os.path.join(directory, executable + ".exe"))
            if candidate and Path.cwd() not in Path(candidate).resolve().parents:
                executable = candidate
                break
        else:
            raise ValueError(f"No {executable} outside the current folder on PATH")
    result = subprocess.run((executable, *args[1:]), capture_output=True, encoding="utf-8",
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode:
        raise ValueError(f"{args[0]} {args[1]} failed ({result.returncode}): {result.stderr.strip()}")
    return result.stdout.strip()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def connection(read, label):
    rows = []
    cursors = set()
    cursor = None
    count = None
    while True:
        page = read(cursor)
        if count is None:
            count = page["totalCount"]
        require(type(count) is int and count == page["totalCount"], f"{label} count changed")
        rows.extend(page["nodes"])
        info = page["pageInfo"]
        if info["hasNextPage"] is False:
            break
        cursor = info["endCursor"]
        require(info["hasNextPage"] is True and cursor and cursor not in cursors, f"Bad {label} cursor")
        cursors.add(cursor)
    ids = {row["id"] for row in rows}
    require(len(ids) == len(rows) == count and all(ids), f"Incomplete or repeated {label}")
    return rows


def read_pr(args, fields, cursor=None):
    owner, repo = args.repo.split("/")
    query = """query($owner:String!, $repo:String!, $number:Int!%s) {
      repository(owner:$owner, name:$repo) { pullRequest(number:$number) { headRefOid %s } }
    }""" % (", $cursor:String" if "$cursor" in fields else "", fields)
    extra = ["-f", "cursor=" + cursor] if cursor else []
    result = json.loads(run("gh", "api", "graphql", "-f", "query=" + query, "-f", "owner=" + owner,
                            "-f", "repo=" + repo, "-F", f"number={args.number}", *extra))
    require(not result.get("errors"), "GitHub returned errors")
    pr = result["data"]["repository"]["pullRequest"]
    require(pr["headRefOid"] == args.head, "PR head changed")
    return pr


def collect(args, name, fields):
    query = f"{name}(first:100, after:$cursor) {{ {PAGE} nodes {{ {fields} }} }}"
    return connection(lambda cursor: read_pr(args, query, cursor)[name], name)


def comments(thread):
    def read(cursor):
        if not cursor:
            return thread["comments"]
        query = """query($id:ID!, $cursor:String!) { node(id:$id) { ... on PullRequestReviewThread {
          comments(first:100, after:$cursor) { %s nodes { %s } }
        } } }""" % (PAGE, COMMENT)
        result = json.loads(run("gh", "api", "graphql", "-f", "query=" + query, "-f", "id=" + thread["id"],
                                "-f", "cursor=" + cursor))
        require(not result.get("errors"), "GitHub returned comment errors")
        return result["data"]["node"]["comments"]

    return connection(read, "comments")


def checks(args):
    def read(cursor):
        query = """commits(last:1) { nodes { commit { oid statusCheckRollup {
          contexts(first:100, after:$cursor) { %s nodes { %s } }
        } } } }""" % (PAGE, CHECK)
        commit = read_pr(args, query, cursor)["commits"]["nodes"][0]["commit"]
        require(commit["oid"] == args.head, "Checks belong to another commit")
        if commit["statusCheckRollup"] is None and not cursor:
            return dict(totalCount=0, nodes=[], pageInfo=dict(hasNextPage=False))
        return commit["statusCheckRollup"]["contexts"]

    return connection(read, "checks")


def passed(item):
    if item["__typename"] == "StatusContext":
        return item["state"] == "SUCCESS"
    return (item["__typename"] == "CheckRun" and item["status"] == "COMPLETED"
            and item["conclusion"] in ("SUCCESS", "SKIPPED", "NEUTRAL"))


def gate(args):
    threads = collect(args, "reviewThreads", "id isResolved")
    reviews = collect(args, "reviews", REVIEW)
    latest = {}
    for review in sorted(reviews, key=lambda row: row["submittedAt"] or ""):
        state = review["state"]
        require(state in ("APPROVED", "CHANGES_REQUESTED", "COMMENTED", "DISMISSED", "PENDING"), "Unknown review")
        if state in ("APPROVED", "CHANGES_REQUESTED"):
            require(review["author"], f"Missing author of review {review['id']}")
            author = review["author"]["login"]
            require(author and review["submittedAt"], "Incomplete review")
            latest[author] = state
    runs = checks(args)
    pr = read_pr(args, "state isDraft mergeStateStatus reviewDecision headRefName baseRefName")
    reasons = []
    if pr["state"] != "OPEN" or pr["isDraft"] is not False:
        reasons.append("PR closed or draft")
    if pr["mergeStateStatus"] != "CLEAN":
        reasons.append("Merge state is not CLEAN")
    if "CHANGES_REQUESTED" in latest.values() or pr["reviewDecision"] not in (None, "APPROVED"):
        reasons.append("Review blocks the merge")
    if any(row["isResolved"] is not True for row in threads):
        reasons.append("Open review thread")
    if not runs:
        reasons.append("No checks or statuses yet")
    for item in runs:
        if passed(item):
            continue
        pending = ((item["__typename"] == "CheckRun" and item["status"] in
                    ("EXPECTED", "QUEUED", "IN_PROGRESS", "PENDING", "REQUESTED", "WAITING"))
                   or (item["__typename"] == "StatusContext" and item["state"] in ("PENDING", "EXPECTED")))
        reason = "Pending checks" if pending else "Failed or unknown checks"
        if reason not in reasons:
            reasons.append(reason)
    if args.branch:
        require(args.branch == pr["headRefName"], "Wrong local branch")
        ref = "refs/heads/" + args.branch
        run("git", "check-ref-format", ref)
        if run("git", "rev-list", "--max-count=1", args.head + ".." + ref, "--"):
            reasons.append("Local commits outside the PR")
    return dict(pr=pr, checks=runs, reviews=latest, threads=threads, localBranch=args.branch, reasons=reasons)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("gate", "threads"))
    parser.add_argument("repo", metavar="OWNER/REPO")
    parser.add_argument("number", type=int)
    parser.add_argument("head", help="Full expected PR head SHA")
    local = parser.add_mutually_exclusive_group()
    local.add_argument("--branch", help="Local PR branch in the current repository")
    local.add_argument("--no-local-branch", action="store_true")
    args = parser.parse_args(argv)
    if args.mode == "gate" and not (args.branch or args.no_local_branch):
        parser.error("Name the local branch or pass --no-local-branch")
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", args.repo) or args.number < 1:
        parser.error("Expected OWNER/REPO and a positive PR number")
    if not re.fullmatch("[0-9a-f]{40}", args.head):
        parser.error("Expected a full head SHA")
    try:
        if args.mode == "gate":
            facts = gate(args)
        else:
            fields = THREAD + " comments(first:100) { %s nodes { %s } }" % (PAGE, COMMENT)
            threads = collect(args, "reviewThreads", fields)
            for thread in threads:
                thread["comments"] = comments(thread)
            read_pr(args, "")
            facts = dict(threads=threads, reasons=[])
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        facts = dict(reasons=[f"Read failed: {error}"])
    stop = bool(facts["reasons"])
    print(json.dumps(dict(head=args.head, verdict="STOP" if stop else "PASS", **facts)))
    return int(stop)


if __name__ == "__main__":
    sys.exit(main())
