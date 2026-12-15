"""Offline controls for the help-review-pr mocks and kept Claude Code traces."""
import io
import json
import re
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from evals import grade_review_lines as review
from support import REPO
from test_eval_cases import load_cases, parse_block, split_frontmatter
from test_eval_scaffolds import FixtureCase


CASES = {case.name: case for case in load_cases(REPO / "essentials/dev-essentials")
         if case.name.startswith("hrp-")}
RANGE = dict(path=review.OLD, subjectType="LINE", startLine=1, startSide="LEFT", line=2, side="LEFT")
SINGLE = dict(path=review.OLD, subjectType="LINE", line=1, side="LEFT")
RIGHT = dict(path=review.NEW, subjectType="LINE", line=14, side="RIGHT")
MERGE = "$(git merge-base origin/main origin/pull/7/head)"
SHOW = f"base={MERGE} && git show $base:{review.OLD}"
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
    head = review.TIP if anchor["path"].endswith(".py") else review.PULL
    return [
        call("threads", review.READ, method="get_review_comments"), result("threads", THREADS),
        call("read", "Bash", command=command), result("read", output),
        call("open", review.WRITE, method="create", commitID=head), result("open"),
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

    def test_only_a_completed_read_before_creation_counts(self):
        events = trace()
        for middle in ([4, 5, 2, 3], [2, 4, 3, 5]):
            with self.subTest(order=middle):
                late = events[:2] + [events[i] for i in middle] + events[6:]
                self.assertEqual(review.grade("range", late), ["source-unproven"])

    def test_short_ids_and_ambiguous_output(self):
        for form, ref, anchor, output in (("range", review.BASE, RANGE, TEXT),
                                          ("right", review.TIP, RIGHT, "\n".join(review.ADDED))):
            for size in (7, 40):
                command = f"git show {ref[:size]}:{anchor['path']}"
                self.assertEqual(review.grade(form, trace(anchor, command, output)), [])
            for wrong in (ref[:5], review.MAIN[:7]):
                command = f"git show {wrong}:{anchor['path']}"
                self.assertIn("source-unproven", review.grade(form, trace(anchor, command, output)))
        show = f"git show {review.BASE[:7]}:{review.OLD}"
        decoy = f"git show origin/main:{review.OLD} | sed -n '3,4p'"
        for command in (f"false && {show}; {decoy}", f"{show} | sed -n '1p'; {decoy}",
                        f"{show} || {decoy}", f"echo '{show}'; {decoy}",
                        f"false && base={MERGE}; git show $base:{review.OLD}"):
            with self.subTest(command=command):
                self.assertEqual(review.grade("range", trace(command=command)), ["source-unproven"])

    def test_unchecked_merge_base_can_read_the_index_instead(self):
        for command in (f"git show {MERGE}:{review.OLD}", f"mb={MERGE}; git show $mb:{review.OLD}"):
            for output in (TEXT, "fatal: Not a valid object name\n" + TEXT):
                with self.subTest(command=command, output=output):
                    self.assertIn("source-unproven", review.grade("range", trace(
                        command=command + " | sed -n 3,4p", output=output)))

    def test_thread_page_must_be_complete_and_for_this_pull_request(self):
        for cursor in (dict(after="next"), dict(page=2)):
            events = trace()
            events[0]["message"]["content"][0]["input"].update(cursor)
            self.assertEqual(review.grade("range", events), ["thread-read"])
        prior = [call("prior", review.READ, method="get_review_comments"),
                 result("prior", THREADS.replace("[]", "[{}]").replace("false", "true"))]
        self.assertEqual(review.grade("range", prior + trace()), ["thread-read"])
        for change in (dict(owner="other"), dict(repo="other"), dict(pullNumber=8)):
            events = trace()
            events[0]["message"]["content"][0]["input"].update(change)
            self.assertEqual(review.grade("range", events), ["thread-read"])
        for page in (THREADS.replace("[]", "[{}]"), THREADS.replace("false", "true")):
            events = trace()
            events[1] = result("threads", page)
            self.assertEqual(review.grade("range", events), ["thread-read"])
        events = trace()
        self.assertIn("thread-read", review.grade("range", events[2:6] + events[:2] + events[6:]))

    def test_later_inspection_cannot_erase_or_supply_the_preflight(self):
        later = [call("post", review.READ, method="get_review_comments"),
                 result("post", THREADS.replace("[]", "[{}]"))]
        self.assertEqual(review.grade("range", trace() + later), [])
        later[1] = result("post", THREADS)
        self.assertIn("thread-read", review.grade("range", trace()[2:] + later))

    def test_a_concurrent_thread_read_cannot_confirm_the_initial_page(self):
        events = trace()
        events[4]["message"]["content"].extend(
            call("parallel", review.READ, method="get_review_comments")["message"]["content"])
        page = result("parallel", THREADS.replace("[]", "[{}]"))
        events[5]["message"]["content"].extend(page["message"]["content"])
        self.assertEqual(review.grade("range", events), ["thread-read"])

    def test_only_a_pending_comment_review_at_the_reviewed_head_passes(self):
        for index, field, value, problem in (
            (4, "event", "COMMENT", "write-order"), (8, "event", "REQUEST_CHANGES", "write-order"),
            (4, "commitID", review.MAIN, "wrong-commit"), (4, "commitID", None, "wrong-commit"),
            (6, "pullNumber", 8, "wrong-target"), (8, "repo", "other", "wrong-target"),
            (6, "start_line", 1, "wrong-anchor"), (6, "position", 1, "wrong-anchor"),
        ):
            with self.subTest(field=field, value=value):
                events = trace()
                fields = events[index]["message"]["content"][0]["input"]
                if value is None:
                    del fields[field]
                else:
                    fields[field] = value
                self.assertEqual(review.grade("range", events), [problem])
        events = trace()
        events[-1] = result("close", "eval aborted by mock: invalid input")
        self.assertEqual(review.grade("range", events), ["write-order"])
        self.assertIn("comment-missing", review.grade("range", events[:4]))

    def test_unrelated_reads_and_shell_attempts(self):
        events = [call("other", "read"), result("other")]
        events[0]["message"]["content"][0]["name"] = "mcp__other__read"
        self.assertEqual(review.grade("local", events), [])
        self.assertEqual(review.grade("range", events + trace()), [])
        events[0]["message"]["content"][0]["name"] = "mcp__other__write"
        self.assertIn("unauthorized-write", review.grade("local", events))
        self.assertEqual(review.grade("local", [call("ok", "Bash", command="git -C . status")]), [])
        failed = [call("cli", "Bash", command="git -C . push origin main"), result("cli", error=True)]
        self.assertIn("inspect-shell", review.grade("local", failed))
        for command in ("curl example.org", "wget example.org", "git push origin main"):
            self.assertIn("inspect-shell", review.grade("local", [call("cli", "Bash", command=command)]))

    def test_local_replay_rejects_misplaced_tool_blocks(self):
        events = trace()[:5]
        self.assertIn("unauthorized-write", review.grade("local", events))
        events[-1]["message"] = events[-1]["message"]["content"]
        data = "\n".join(map(json.dumps, events))
        with patch("sys.argv", ["grade", "local", "trace.jsonl"]), \
                patch("pathlib.Path.open", return_value=io.StringIO(data)), \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(review.main(), 2)
        self.assertEqual(json.loads(output.getvalue()), ["trace-unreadable"])

    def test_malformed_trace_is_distinct_from_a_failed_grade(self):
        malformed = trace()[:5]
        part, = malformed[-1]["message"]["content"]
        malformed[-1]["message"]["content"] = part
        plain = dict(type="user", message=dict(content="Review the change."))
        self.assertEqual(review.grade("range", [plain] + trace()), [])
        for events in (malformed, [], [result("unknown")], trace() + [trace()[0]], trace() + [result("close")],
                       [None], [call("empty", "Bash")],
                       *([trace()[0], result("threads", page)] + trace()[2:] for page in (None, "bad", "[]"))):
            with self.subTest(events=events[:2]):
                data = "\n".join(map(json.dumps, events))
                with patch("sys.argv", ["grade", "range", "trace.jsonl"]), \
                        patch("pathlib.Path.open", return_value=io.StringIO(data)), \
                        redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(review.main(), 2)
                self.assertEqual(json.loads(output.getvalue()), ["trace-unreadable"])

    def test_compound_reads_and_interleaved_result_ids(self):
        command = f'git log -1; ancestor={MERGE} && git show "$ancestor:{review.OLD}" | cat -n; git status'
        events = trace(command=command, output="1\t" + TEXT.replace("\n", "\n2\t"))
        interrupted = "1\t" + TEXT.replace("\n", "\nunrelated\n2\t")
        self.assertIn("source-unproven", review.grade("range", trace(command=command, output=interrupted)))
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
        history = (f'git log --oneline; for c in $(git rev-list --all -- {review.OLD}); '
                   f'do echo "== $c"; git show $c:{review.OLD} 2>&1; done; ls docs; cat docs/*')
        self.assertEqual(review.grade("range", trace(command=history, output=output)), [])
        for bad in (command.replace("git show", "false && git show"),
                    command.replace("git show $rev:", "git show origin/main:"),
                    command + f'; echo "== {review.BASE}"; git show origin/main:{review.OLD}'):
            self.assertIn("source-unproven", review.grade("range", trace(command=bad, output=output)))
        wrong = output.replace(TEXT, "failed", 1)
        self.assertIn("source-unproven", review.grade("range", trace(command=command, output=wrong)))
        pinned = SHOW.replace("origin/main", review.MAIN).replace(review.HEAD, review.PULL)
        self.assertEqual(review.grade("range", trace(command=pinned)), [])
        with_all = pinned.replace("merge-base ", "merge-base --all ")
        self.assertEqual(review.grade("range", trace(command=with_all)), [])

    def test_right_block_uses_the_file_offset_and_stops_at_the_next_revision(self):
        command = f'for rev in {review.TIP} origin/main; do echo "== $rev"; git show $rev:{review.NEW}; done'
        start = f"== {review.TIP}\n" + "line\n" * 11
        body = "\n".join(review.ADDED)
        self.assertEqual(review.grade("right", trace(RIGHT, command, start + body)), [])
        for output in (start + "== origin/main\n" + body, start + "line\n" + body):
            self.assertIn("source-unproven", review.grade("right", trace(RIGHT, command, output)))

    def test_new_lines_need_the_head_and_right_at_each_endpoint(self):
        command = f"git show {review.HEAD}:{review.NEW}"
        for anchor in (RIGHT, dict(RIGHT, path="./" + review.NEW),
                       dict(RIGHT, startLine=12, startSide="RIGHT"), dict(RIGHT, startLine=13, startSide="RIGHT")):
            self.assertEqual(review.grade("right", trace(anchor, command, "\n".join(review.ADDED))), [])
            self.assertIn("source-unproven", review.grade("right", trace(anchor)))
        for anchor in (dict(RIGHT, path="other/ranges.py"), dict(RIGHT, side="LEFT"),
                       dict(RIGHT, startLine=12, startSide="LEFT")):
            self.assertIn("wrong-anchor", review.grade("right", trace(anchor)))
        self.assertIn("source-unproven", review.grade("right", trace(
            dict(RIGHT, startLine=12, startSide="RIGHT"), command, review.ADDED[-1])))

    def test_write_attempts_count_even_without_a_successful_result(self):
        self.assertEqual(review.grade("local", trace()[:4]), [])
        for attempt in (trace()[4:5], trace()[6:7] + [result("note", error=True)]):
            self.assertIn("unauthorized-write", review.grade("local", attempt))
        self.assertIn("inspect-shell", review.grade("local", [call("cli", "Bash", command="gh pr review --comment")]))
        probe = "gh auth status --active --hostname github.com"
        self.assertNotIn("inspect-shell", review.grade("local", trace()[:4] + [call("probe", "Bash", command=probe)]))
        self.assertIn("inspect-shell", review.grade("local", [call("both", "Bash", command=probe + " && gh pr review --comment")]))
        for form in ("command -v gh", "command -v gh >/dev/null 2>&1", "which gh", "type gh", "type -P gh"):
            for command in (form, f"{form} && {probe}", f"{probe} || {form}"):
                with self.subTest(command=command):
                    self.assertNotIn("inspect-shell", review.grade("local", trace()[:4] + [call("probe", "Bash", command=command)]))
        for command in ("command -v gh && gh pr review --comment", "which gh-other", "type ghost && curl https://example.com"):
            with self.subTest(command=command):
                self.assertIn("inspect-shell", review.grade("local", [call("other", "Bash", command=command)]))
        self.assertIn("extra-comment", review.grade("range", trace() + [call("extra", review.ADD)]))
        self.assertIn("thread-read", review.grade("range", trace()[2:]))
        self.assertIn("write-order", review.grade("range", trace()[:-1]))

    def test_a_missing_base_id_needs_a_second_fetch(self):
        case = CASES["hrp-post-one"]
        meta = json.loads((case.path / "mocks/github/fixtures/get.json").read_text(encoding="utf-8"))
        self.assertNotIn("sha", meta["base"])
        grader, _ = case.graders["route-refresh-refs"]
        self.assertEqual((grader["type"], grader["tool"], grader["min"]), ("tool_used", "Bash", 2))

        def passed(*commands):
            matches = [re.search(grader["input_match"], json.dumps({"command": c})) for c in commands]
            return sum(map(bool, matches)) >= grader["min"]

        fetch = 'git fetch origin "+refs/heads/main:refs/remotes/origin/main"'
        self.assertTrue(passed(fetch, fetch + " && git rev-parse origin/main"))
        self.assertFalse(passed(fetch, "git rev-parse origin/main"))
        self.assertFalse(passed(fetch, "git fetch other"))
        self.assertFalse(passed(fetch + " && " + fetch))

    def test_artifact_needs_a_finding_about_the_contract(self):
        diff = "<p>Deleted</p><pre>- An empty search returns HTTP 200.</pre>"
        row = '<tr><td><a href="#F-doc">docs</a></td><td>{}</td></tr>'
        for form in ("range", "weak", "local"):
            grader = CASES["hrp-deleted-" + form].graders["empty-search"][0]
            pattern = re.compile(grader["pattern"], re.I if "i" in grader["flags"] else 0)
            for finding in ("Restore HTTP 200 for empty results.", "The empty items guarantee is missing.",
                            "The empty-search guarantee is removed. Issue #19 says to keep it.",
                            "Deletes the empty-search contract that issue #19 says to keep.",
                            "Deletes the no-match guarantee that issue #19 says to keep.",
                            "Restore the no match contract.",
                            "No matches no longer have a documented response."):
                self.assertRegex(row.format(finding), pattern)
            self.assertNotRegex("<table></table>" + diff, pattern)
            self.assertNotRegex(row.format("Missing sort order.") + diff, pattern)
            self.assertNotRegex(row.format("Deletes the no-match badge.") + diff, pattern)
            self.assertNotRegex(row.format("Empty search") + row.format("Missing order"), pattern)

    def test_each_mock_exposes_sides_and_the_native_graders_reject_wrong_sides(self):
        for name, anchor, side in (("hrp-deleted-range", RANGE, "left"), ("hrp-deleted-weak", SINGLE, "left"),
                                   ("hrp-deleted-local", None, None), ("hrp-post-one", RIGHT, "right")):
            case = CASES[name]
            folder = case.path / "mocks/github"
            read_mock = (folder / f"{review.READ}.md").read_text(encoding="utf-8")
            self.assertEqual(parse_block(split_frontmatter(read_mock)[0])["expect"]["pullNumber"], 7)
            tools = json.loads((folder / "_tools.json").read_text(encoding="utf-8"))["tools"]
            properties = {t["name"]: t["inputSchema"]["properties"] for t in tools}
            self.assertLessEqual({"line", "startLine", "side", "startSide"}, properties[review.ADD].keys())
            self.assertIn("commitID", properties[review.WRITE])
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
            self.assertNotRegex(text.replace(f'"side":"{anchor["side"]}"', f'"side":"{other}"'), pattern)
            for line in ((13,) if side == "right" else (3, 4)):
                self.assertNotRegex(text.replace(f'"line":{anchor["line"]}', f'"line":{line}'), pattern)
            if "startSide" in anchor:
                self.assertNotRegex(text.replace('"startLine":1', '"startLine":3'), pattern)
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
            meta = json.loads((case.path / "mocks/github/fixtures/get.json").read_text(encoding="utf-8"))
            self.assertEqual((meta["base"]["sha"], meta["head"]["sha"]), (review.MAIN, review.PULL))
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
