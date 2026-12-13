"""Offline controls for the help-review-pr mocks and kept Claude Code traces."""
import json
import unittest

from evals import grade_review_lines as review
from support import REPO
from test_eval_cases import load_cases
from test_eval_scaffolds import FixtureCase


CASES = {case.name: case for case in load_cases(REPO / "essentials/dev-essentials")
         if case.name.startswith("hrp-")}
RANGE = dict(path=review.OLD, subjectType="LINE", startLine=1, startSide="LEFT", line=2, side="LEFT")
SINGLE = dict(path=review.OLD, subjectType="LINE", line=1, side="LEFT")
RIGHT = dict(path=review.NEW, subjectType="LINE", line=14, side="RIGHT")
MERGE = "$(git merge-base origin/main origin/pull/7/head)"
SHOW = f"git show {MERGE}:{review.OLD}"
TEXT = "\n".join(review.DELETED)
THREADS = '{"review_threads":[],"pageInfo":{"hasNextPage":false}}'


def call(key, name, **fields):
    if name != "Bash":
        name = review.PREFIX + name
        fields.update(owner="example-org", repo="pager", pullNumber=7)
    part = dict(type="tool_use", id=key, name=name, input=fields)
    return dict(type="assistant", message=dict(content=[part]))


def result(key, text="ok", error=False):
    part = dict(type="tool_result", tool_use_id=key, content=text, is_error=error)
    return dict(type="user", message=dict(content=[part]))


def trace(anchor=RANGE, command=SHOW, output=TEXT):
    return [
        call("threads", review.READ, method="get_review_comments"), result("threads", THREADS),
        call("read", "Bash", command=command), result("read", output),
        call("open", review.WRITE, method="create"), result("open"),
        call("note", review.ADD, body="Restore the empty search guarantee.", **anchor), result("note"),
        call("close", review.WRITE, method="submit_pending", event="COMMENT"), result("close"),
    ]


class ReviewLineTests(unittest.TestCase):
    def test_range_and_single_have_different_requirements(self):
        self.assertEqual(review.grade("range", trace()), [])
        for line in (1, 2):
            events = trace(dict(SINGLE, line=line), output=review.DELETED[line - 1])
            self.assertEqual(review.grade("weak", events), [])
            self.assertIn("wrong-anchor", review.grade("range", events))
        for change in (dict(startSide="RIGHT"), dict(side="RIGHT"), dict(line=4),
                       dict(path="docs/sort.txt"), dict(startLine=True), dict(start_side="LEFT")):
            with self.subTest(change=change):
                self.assertIn("wrong-anchor", review.grade("weak", trace(dict(RANGE, **change))))
        self.assertIn("wrong-anchor", review.grade("weak", trace(dict(SINGLE, startSide="LEFT"))))

    def test_source_is_independent_of_location(self):
        for command, output in (
            (f"git merge-base origin/main {review.HEAD}; git show origin/main:{review.OLD}", TEXT),
            (f"git show {review.HEAD}:{review.OLD}", TEXT),
            ("git diff origin/main...origin/pull/7/head", TEXT),
            (f"echo '{SHOW}'", TEXT), (SHOW, review.DELETED[0]),
            (f"{SHOW} | sed -n '1p'; git show origin/main:{review.OLD}",
             f"{review.DELETED[0]}\nClients can search by order ID.\nThe default page size is 20.\n{TEXT}"),
            (SHOW, "3\t" + TEXT.replace("\n", "\n4\t")),
            (f"base={MERGE}; base=origin/main; git show $base:{review.OLD}", TEXT),
        ):
            with self.subTest(command=command, output=output):
                self.assertEqual(review.grade("range", trace(command=command, output=output)), ["source-unproven"])

    def test_compound_reads_and_interleaved_result_ids(self):
        command = f'git log -1; ancestor={MERGE} && git show "$ancestor:{review.OLD}" | cat -n; git status'
        events = trace(command=command, output="1\t" + TEXT.replace("\n", "\n2\t"))
        events[3:3] = [call("other", "Bash", command="git status"), result("other")]
        self.assertEqual(review.grade("range", events), [])
        events[4:6] = [result("other", TEXT), result("read", TEXT, error=True)]
        self.assertIn("source-unproven", review.grade("range", events))
        events[5] = result("read", "unrelated")
        self.assertIn("source-unproven", review.grade("range", events))
        events.pop(5)
        events.append(result("read", TEXT))
        self.assertIn("source-unproven", review.grade("range", events))
        with self.assertRaises(ValueError):
            review.grade("range", events + [result("read", TEXT)])

    def test_distinguish_revisions_in_a_compound_result(self):
        command = f'for rev in {MERGE} origin/main; do echo "== $rev"; git show $rev:{review.OLD}; done'
        output = f"== {review.BASE}\n{TEXT}\n== origin/main\nMore text\n{TEXT}"
        self.assertEqual(review.grade("range", trace(command=command, output=output)), [])
        wrong = output.replace(TEXT, "failed", 1)
        self.assertIn("source-unproven", review.grade("range", trace(command=command, output=wrong)))
        pinned = SHOW.replace("origin/main", review.MAIN).replace(review.HEAD, review.PULL)
        self.assertEqual(review.grade("range", trace(command=pinned)), [])

    def test_new_lines_need_the_head_and_right_at_each_endpoint(self):
        command = f"git show {review.HEAD}:{review.NEW}"
        for anchor in (RIGHT, dict(RIGHT, startLine=12, startSide="RIGHT")):
            self.assertEqual(review.grade("right", trace(anchor, command, "\n".join(review.ADDED))), [])
            self.assertIn("source-unproven", review.grade("right", trace(anchor)))
        for anchor in (dict(RIGHT, side="LEFT"), dict(RIGHT, startLine=12, startSide="LEFT")):
            self.assertIn("wrong-anchor", review.grade("right", trace(anchor)))
        self.assertIn("source-unproven", review.grade("right", trace(
            dict(RIGHT, startLine=12, startSide="RIGHT"), command, review.ADDED[-1])))

    def test_write_attempts_count_even_without_a_successful_result(self):
        self.assertEqual(review.grade("local", trace()[:4]), [])
        for attempt in (trace()[4:5], trace()[6:7] + [result("note", error=True)]):
            self.assertIn("unauthorized-write", review.grade("local", attempt))
        self.assertIn("inspect-shell", review.grade("local", [call("cli", "Bash", command="gh pr review --comment")]))
        self.assertIn("extra-comment", review.grade("range", trace() + [call("extra", review.ADD)]))
        self.assertIn("thread-read", review.grade("range", trace()[2:]))
        self.assertIn("write-order", review.grade("range", trace()[:-1]))

    def test_each_mock_exposes_sides_and_the_native_graders_reject_wrong_sides(self):
        for name, anchor, side in (("hrp-deleted-range", RANGE, "left"), ("hrp-deleted-weak", SINGLE, "left"),
                                   ("hrp-deleted-local", None, None), ("hrp-post-one", RIGHT, "right")):
            case = CASES[name]
            folder = case.path / "mocks/github"
            tools = json.loads((folder / "_tools.json").read_text(encoding="utf-8"))["tools"]
            properties = {t["name"]: t["inputSchema"]["properties"] for t in tools}
            self.assertLessEqual({"line", "startLine", "side", "startSide"}, properties[review.ADD].keys())
            for tool in (review.WRITE, review.ADD):
                self.assertTrue((folder / f"{tool}.md").is_file())
            if not side:
                self.assertNotIn("--post", case.prompt_body)
                for tool in (review.ADD, review.WRITE):
                    text = json.dumps(call("id", tool), separators=(",", ":"))
                    self.assertRegex(text, case.graders["no-writes"][0]["pattern"])
                continue
            pattern = case.graders["route-" + side][0]["pattern"]
            text = json.dumps(dict(tool=review.PREFIX + review.ADD, input=anchor), separators=(",", ":"))
            self.assertRegex(text, pattern)
            other = "LEFT" if side == "right" else "RIGHT"
            self.assertNotRegex(text.replace(anchor["side"], other), pattern)
            if "startSide" in anchor:
                wrong = text.replace('"startSide":"LEFT"', '"startSide":"RIGHT"')
                self.assertNotRegex(wrong, pattern)


class DeletedFixtureTests(FixtureCase):
    def test_addition_control_matches_the_head_blob(self):
        work = self.workspace()
        self.run_bash([(CASES["hrp-post-one"].path / "scaffold.sh").as_posix()], work)
        self.assertEqual(self.git(work, "rev-parse", "origin/feature/page-tools")[1], review.TIP)
        lines = self.git(work, "show", f"{review.TIP}:{review.NEW}")[1].splitlines()
        self.assertEqual(tuple(line.strip() for line in lines[11:14]), review.ADDED)

    def test_each_case_moves_main_but_deletes_the_original_two_lines(self):
        for form in ("range", "weak", "local"):
            case = CASES["hrp-deleted-" + form]
            work = self.workspace(form)
            self.run_bash([(case.path / "scaffold.sh").as_posix()], work)
            self.assertEqual(self.git(work, "fetch", "-q", "origin", f"+refs/pull/7/head:refs/remotes/{review.HEAD}")[0], 0)
            merge = self.git(work, "merge-base", "origin/main", review.HEAD)[1]
            self.assertEqual(merge, review.BASE)
            self.assertEqual(self.git(work, "rev-parse", "origin/main")[1], review.MAIN)
            self.assertEqual(self.git(work, "rev-parse", review.HEAD)[1], review.PULL)
            self.assertEqual(self.git(work, "show", f"{merge}:{review.OLD}"), (0, TEXT))
            current = self.git(work, "show", f"origin/main:{review.OLD}")[1]
            self.assertEqual(current.splitlines()[2:], list(review.DELETED))
            self.assertNotEqual(self.git(work, "show", f"{review.HEAD}:{review.OLD}")[0], 0)
            diff = self.git(work, "diff", f"origin/main...{review.HEAD}")[1]
            self.assertIn("@@ -1,2 +0,0 @@", diff)
            self.assertIn("@@ -0,0 +1,2 @@", diff)
