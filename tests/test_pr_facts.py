"""Exercise the command with recorded shapes of GitHub replies."""
import contextlib
import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from support import REPO, load_module

facts = load_module("pr_facts", REPO / "essentials/dev-essentials/scripts/pr_facts.py")
HEAD = "a" * 40


def page(*rows, more=False, total=None):
    return dict(totalCount=len(rows) if total is None else total, nodes=rows,
                pageInfo=dict(hasNextPage=more, endCursor="next"))


def review(key, state):
    return dict(id=str(key), author=dict(login="reader"), submittedAt=f"2026-01-0{key}", state=state)


class PrFactsTests(unittest.TestCase):
    def setUp(self):
        self.comment_errors = []
        self.pr = dict(headRefOid=HEAD, headRefName="feature", state="OPEN", isDraft=False,
                       mergeStateStatus="CLEAN", reviewDecision=None)
        self.thread = dict(id="thread", isResolved=True)
        self.run = dict(id="run", __typename="CheckRun", status="COMPLETED", conclusion="SUCCESS")
        self.commit = dict(oid=HEAD, statusCheckRollup=dict(contexts=page(self.run)))
        self.pages = [dict(reviewThreads=page(self.thread)), dict(reviews=page()),
                      dict(commits=dict(nodes=[dict(commit=self.commit)])), self.pr]

    def call(self, mode="gate", ahead=""):
        def reply(args, **kwargs):
            if os.name == "nt":
                self.assertTrue(Path(args[0]).is_absolute())
                self.assertNotIn(Path.cwd(), Path(args[0]).resolve().parents)
            args = (Path(args[0]).stem, *args[1:])
            if args[0] == "git":
                self.assertIn(args[1], ("check-ref-format", "rev-list"))
                if args[1] == "rev-list":
                    self.assertIn(HEAD + "..refs/heads/feature", args)
                    return result(ahead)
                return result("")
            self.assertEqual(args[:3], ("gh", "api", "graphql"))
            self.assertNotIn("mutation", args[4])
            data = self.pages.pop(0)
            for name in ("reviewThreads", "reviews", "commits"):
                if name in data:
                    self.assertIn(name + "(", args[4])
            if "node" in data or (data.get("reviewThreads") and data["reviewThreads"]["nodes"][0]["id"] == "other"):
                self.assertIn("cursor=next", args)
            if "node" not in data:
                data = dict(repository=dict(pullRequest=dict({"headRefOid": HEAD}, **data)))
            errors = self.comment_errors if "node" in data else getattr(self, "errors", [])
            return result(json.dumps(dict(data=data, errors=errors)))

        def result(output):
            return facts.subprocess.CompletedProcess([], 0, stdout=output)

        out = io.StringIO()
        with patch.object(facts.subprocess, "run", reply), contextlib.redirect_stdout(out):
            status = facts.main([mode, "team/project", "12", HEAD, "--branch", "feature"])
        data = json.loads(out.getvalue())
        self.assertEqual(data["head"], HEAD)
        self.assertEqual(status, int(data["verdict"] == "STOP"))
        return data

    def test_latest_decisive_review(self):
        self.pages[1] = dict(reviews=page(review(2, "APPROVED"), review(1, "CHANGES_REQUESTED")))
        self.assertEqual(self.call()["verdict"], "PASS")

    def test_comment_does_not_clear_a_request(self):
        self.pages[1] = dict(reviews=page(review(1, "CHANGES_REQUESTED"), review(2, "COMMENTED")))
        self.assertIn("Review blocks the merge", self.call()["reasons"])

    def test_missing_reviewer(self):
        self.pages[1] = dict(reviews=page(dict(review(1, "APPROVED"), author=None)))
        self.assertIn("Missing author of review 1", self.call()["reasons"][0])

    def test_open_thread_alone_blocks_merge(self):
        self.thread.update(isResolved=False, isOutdated=True)
        self.assertEqual(self.call()["reasons"], ["Open review thread"])

    def test_all_blocks_including_a_later_page_and_unpushed_work(self):
        self.pages[:1] = [dict(reviewThreads=page(self.thread, more=True, total=2)),
                          dict(reviewThreads=page(dict(id="other", isResolved=False, isOutdated=True), total=2))]
        self.run.update(status="IN_PROGRESS")
        self.pr.update(isDraft=True, mergeStateStatus="UNKNOWN")
        self.assertEqual(len(self.call(ahead="b" * 40)["reasons"]), 5)

    def test_truncated_result(self):
        self.pages[0]["reviewThreads"]["totalCount"] = 2
        self.assertIn("Incomplete", self.call()["reasons"][0])

    def test_new_head_at_final_read(self):
        self.pr["headRefOid"] = "b" * 40
        self.assertIn("head changed", self.call()["reasons"][0])

    def test_push_during_comment_read(self):
        self.thread.update(comments=page(dict(id="one")))
        self.pages[1:] = [dict(headRefOid="b" * 40)]
        self.assertIn("head changed", self.call("threads")["reasons"][0])

    @patch.object(facts.subprocess, "run", side_effect=AssertionError("Unexpected external command"))
    def test_explicit_local_branch_choice(self, command):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            facts.main(["gate", "team/project", "12", HEAD])
        self.assertEqual(error.exception.code, 2)
        command.assert_not_called()

    def test_errors_with_partial_data(self):
        self.errors = [dict(message="incomplete")]
        self.assertIn("GitHub returned errors", self.call()["reasons"][0])

    def test_partial_comment_page_stops_the_read(self):
        self.thread.update(comments=page(dict(id="one"), more=True, total=2))
        self.pages[1:] = [dict(node=dict(comments=page(dict(id="two"), total=2))), self.pr]
        self.comment_errors = [dict(message="incomplete")]
        self.assertIn("GitHub returned comment errors", " ".join(self.call("threads")["reasons"]))

    def test_pending_commit_status(self):
        self.commit["statusCheckRollup"]["contexts"] = page(dict(id="commit", __typename="StatusContext", state="PENDING"))
        self.assertEqual(self.call()["reasons"], ["Pending checks"])

    def test_skipped_and_neutral_checks_alongside_success(self):
        self.commit["statusCheckRollup"]["contexts"] = page(
            self.run, dict(self.run, id="skip", conclusion="SKIPPED"), dict(self.run, id="neutral", conclusion="NEUTRAL"))
        self.assertEqual(self.call()["verdict"], "PASS")

    def test_repeated_cursor(self):
        self.pages[:2] = [dict(reviewThreads=page(dict(id=name), more=True, total=3))
                          for name in ("thread", "other")]
        self.assertIn("Bad reviewThreads cursor", self.call()["reasons"][0])

    def test_absence_and_pending_are_distinct_from_failed_checks(self):
        self.commit["statusCheckRollup"] = None
        self.assertEqual(self.call()["reasons"], ["No checks or statuses yet"])
        self.setUp()
        self.run["status"] = "QUEUED"
        self.assertEqual(self.call()["reasons"], ["Pending checks"])
        self.setUp()
        self.run["conclusion"] = "FAILURE"
        self.assertEqual(self.call()["reasons"], ["Failed or unknown checks"])

    def test_checks_on_another_commit(self):
        self.commit["oid"] = "b" * 40
        self.assertIn("another commit", self.call()["reasons"][0])

    def test_missing_and_failed_checks(self):
        for checks in (page(), page(dict(self.run, conclusion="FAILURE")),
                       page(dict(id="a", __typename="StatusContext", state="ERROR")), None):
            with self.subTest(checks=checks):
                self.setUp()
                self.commit["statusCheckRollup"]["contexts"] = checks
                self.assertEqual(self.call()["verdict"], "STOP")

    def test_closed_blocked_and_wrong_branch(self):
        for change in (dict(state="CLOSED"), dict(reviewDecision="REVIEW_REQUIRED"), dict(headRefName="other")):
            with self.subTest(change=change):
                self.setUp()
                self.pr.update(change)
                self.assertEqual(self.call()["verdict"], "STOP")

    def test_nested_comments(self):
        self.thread.update(comments=page(dict(id="one"), more=True, total=2))
        self.pages[1:] = [dict(node=dict(comments=page(dict(id="two"), total=2))), self.pr]
        self.assertEqual(self.call("threads")["threads"][0]["comments"], [dict(id="one"), dict(id="two")])
