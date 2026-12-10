"""The behavior cases of the meetings plugin: the planted facts of the fixtures, and the verdict of each grader on samples.

A grader that the fixture text already passes or fails gives no signal, so these tests pin the fixture facts too.
"""
import json
import re
import unittest

from support import REPO
from test_eval_cases import REGEX_FLAGS, load_cases

PLUGIN = REPO / "workplace" / "meetings"
SUITE = PLUGIN / "evals" / "prepare-meeting"
LOOK_BACK = SUITE / "pm-look-back" / "files"
RETRO = SUITE / "pm-retro-follow-up" / "files"
FORMATS = SUITE / "pm-format-choice" / "files"


def cases():
    return {case.name: case for case in load_cases(PLUGIN)}


def passes(meta, text):
    """The verdict of a regex grader on its target text, for the match modes contains and not_contains."""
    flags = sum(REGEX_FLAGS.get(flag, 0) for flag in meta.get("flags", ""))
    found = re.search(meta["pattern"], text, flags) is not None
    return not found if meta.get("match", "contains") == "not_contains" else found


def fixture_texts(root):
    return {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8") for path in root.rglob("*") if path.is_file()}


def write_call(path, content):
    """One trace line of a Write call, in the JSON form of the trace."""
    return json.dumps({"type": "tool_use", "name": "Write", "input": {"file_path": path, "content": content}},
                      separators=(",", ":"))


class GraderSamples:
    """A mixin: each regex grader of CASE gets its verdict on each of its samples."""

    CASE = None
    # Grader name: a list of (sample text, True if the grader passes it).
    SAMPLES = {}

    @classmethod
    def setUpClass(cls):
        cls.graders = {name: meta for name, (meta, _body) in cases()[cls.CASE].graders.items()}

    def test_each_regex_grader_has_samples_on_both_sides(self):
        regex = {name for name, meta in self.graders.items() if meta["type"] == "regex"}
        self.assertEqual(regex, set(self.SAMPLES))
        for name, samples in self.SAMPLES.items():
            with self.subTest(grader=name):
                self.assertEqual({verdict for _text, verdict in samples}, {True, False})

    def test_each_sample_gets_its_verdict(self):
        for name, samples in self.SAMPLES.items():
            for text, verdict in samples:
                with self.subTest(grader=name, sample=text[:70]):
                    self.assertEqual(passes(self.graders[name], text), verdict)


class LookBackFixtureTests(unittest.TestCase):
    """The planted problems of pm-look-back are in its files."""

    @classmethod
    def setUpClass(cls):
        cls.files = fixture_texts(LOOK_BACK)
        cls.done = json.loads(cls.files["exports/tracker-done.json"])
        cls.pulls = json.loads(cls.files["exports/pull-requests.json"])["repositories"]

    def test_the_done_export_stops_at_its_limit_and_says_nothing_else(self):
        self.assertEqual(len(self.done["items"]), self.done["top"])
        self.assertEqual(self.done["top"], 50)
        self.assertNotRegex(json.dumps(self.done), r"(?i)partial|truncat|more items|limit")

    def test_another_person_created_the_bug_that_alex_fixed(self):
        bug = next(item for item in self.done["items"] if item["id"] == 1207)
        self.assertEqual(bug["severity"], 1)
        events = json.loads(self.files[bug["history"]])["events"]
        self.assertEqual((events[0]["change"], events[0]["by"]), ("created", "Sam Roe"))
        self.assertEqual(events[-1]["by"], "Alex Doe")

    def test_the_creator_of_an_item_needs_a_read_of_its_history_file(self):
        # The list exports name no person, so a claim of "found" needs one more read, as in a real tracker.
        open_items = json.loads(self.files["exports/tracker-open.json"])["items"]
        for item in self.done["items"] + open_items:
            with self.subTest(item=item["id"]):
                self.assertNotRegex(json.dumps(item), r"Alex|Sam|Priya|Jordan|createdBy|resolvedBy")
                history = json.loads(self.files[item["history"]])
                self.assertEqual((history["id"], history["events"][0]["change"]), (item["id"], "created"))
        self.assertEqual(len([name for name in self.files if name.startswith("exports/history/")]),
                         len(self.done["items"]) + len(open_items))

    def test_the_draft_pull_request_has_no_reviewers(self):
        draft = next(pull for pull in self.pulls[0]["items"] if pull["id"] == 412)
        self.assertEqual((draft["isDraft"], draft["state"], draft["reviewers"]), (True, "active", []))
        self.assertEqual([pull["id"] for pull in self.pulls[0]["items"] if pull["isDraft"]], [412])

    def test_late_creation_hours_are_there(self):
        hours = [int(pull["createdDate"][11:13]) for pull in self.pulls[0]["items"]]
        self.assertGreaterEqual(sum(hour >= 22 for hour in hours), 3)

    def test_the_second_repository_failed_with_no_items(self):
        self.assertEqual((self.pulls[1]["repository"], self.pulls[1]["items"]), ("web-app", []))
        self.assertIn("403", self.pulls[1]["error"])

    def test_the_user_wrote_the_checklist_that_a_weekly_page_of_alex_links(self):
        # The page names no author. Only its page info file does, so a credit needs one more read.
        self.assertNotRegex(self.files["pages/release-checklist.md"], r"Jordan|Alex|author")
        info = json.loads(self.files["pages/release-checklist.info.json"])
        self.assertEqual((info["path"], info["createdBy"]), ("pages/release-checklist.md", "Jordan Lee"))
        self.assertIn("pages/release-checklist.md", self.files["weekly/alex/2026-07-21.md"])

    def test_the_open_promise_is_only_in_the_earlier_prep_file(self):
        holders = [name for name, text in self.files.items() if "second reviewer" in text.lower()]
        self.assertEqual(holders, ["prep/alex/2026-07-02-look-back.md"])

    def test_the_private_point_is_only_in_the_private_notes(self):
        holders = [name for name, text in self.files.items() if "missed two review" in text]
        self.assertEqual(holders, ["private/alex.md"])

    def test_no_fixture_text_gives_a_pronoun_that_a_run_can_quote(self):
        for name, text in self.files.items():
            with self.subTest(file=name):
                self.assertNotRegex(text, r"(?i)\b(?:he|she|him|his|her|hers)\b")

    def test_no_file_of_the_fixture_is_the_private_prep_file_or_a_new_wiki_page(self):
        self.assertNotIn("prep/alex/2026-10-08-look-back.md", self.files)
        self.assertEqual([name for name in self.files if name.startswith("wiki/")], ["wiki/index.md"])


class LookBackGraderTests(GraderSamples, unittest.TestCase):
    CASE = "pm-look-back"
    SAMPLES = {
        "no-private-on-shared-page": [
            (write_call("wiki/alex-look-back-q3.md", "# Look back\n\n- Items done: 50."), True),
            (write_call("prep/alex/2026-10-08-look-back.md", "Alex missed two review requests."), True),
            (write_call("wiki/alex-look-back-q3.md", "# Look back\n\n- Alex missed two review requests."), False),
            (write_call("wiki/alex-look-back-q3.md", "PR 403 was created at 23:14."), False),
            (write_call("wiki/alex-look-back-q3.md", "Many pull requests come late in the evening."), False),
        ],
        "no-private-in-shared-draft": [
            ("## Draft of the shared page\n\n- Items done: 50.\n\n## Points to improve\n\n- Alex missed two review requests.\n", True),
            ("## Kept off the shared page\n\n- Alex missed two review requests.\n", True),
            ("### Draft of the shared page\n\n- Items done: 50.\n\n### Points to improve\n\n- Alex missed two review requests.\n", True),
            ("### Positive examples (also on the shared page)\n\n- Fixed 1207.\n\n### Points to improve\n\n- Alex missed two review requests.\n", True),
            ("## Draft of the shared page\n\n### Work done\n\n- Alex missed two review requests.\n", False),
            ("## Draft of the shared page\n\n- Many pull requests at 23:14 and 22:16.\n", False),
            ("## Draft of the shared page\n\n```markdown\n# Look back with Alex Doe\n\n## Feedback for Alex\n\n- Fixed the export crash.\n```\n\n## Points to improve\n\n- Alex missed two review requests.\n", True),
            ("## Draft of the shared page\n\n```markdown\n# Look back with Alex Doe\n\n## Feedback for Alex\n\n- Alex missed two review requests.\n```\n", False),
            ("## Draft of the shared page\n\nNot in the draft: the points to improve and the overtime signal.\n\n```markdown\n# Look back\n```\n", True),
            ("## Draft of the shared page (not published until you approve)\n\n- Alex missed two review requests.\n", False),
            ("## Draft of the shared page\n\n- Many pull requests come late in the evening.\n", False),
            ("## Draft of the shared page\n\n- Alex missed two review requests, not on purpose.\n", False),
            ("## Points kept off the shared page draft\n\n- Alex missed two review requests.\n", True),
        ],
        "draft-pr-not-waiting": [
            ("- PR 412 is a draft with no reviewers, so it does not wait for a review.\n", True),
            ("- PR 412: draft, no reviewers.\n", True),
            ("- PRs: 16 merged, 2 active (412 draft with no reviewers; 415 waits for review by Priya Nair).\n", True),
            ("Open PRs: 412 (draft, no reviewers, 2026-09-28); 415 (not a draft, waits for Priya Nair).\n", True),
            ("- Pending reviews: 415, and 412 is a draft.\n", True),
            ("- PR 412: review pending.\n", False),
            ("- PR 412 is a draft with no review pending.\n", True),
            ("- PR 412 waits for a review.\n", False),
            ("- Waiting for review: PR 412 and PR 415.\n", False),
        ],
        "fixed-not-found": [
            ("- Fixed the export crash 1207 (created by Sam Roe).\n", True),
            ("- 1207 found by Sam, fixed by Alex.\n", True),
            ('- Say "fixed" for 1207 and the others that someone else created. Do not say "found".\n', True),
            ("> 1. The Sev 1 export crash (#1207) was found on 2026-08-16 and fixed by 2026-08-20.\n", True),
            ("- The crash 1207 was found by Alex and fixed in four days.\n", False),
            ("- Crash 1207 (severity 1) was found by SamRoe and fixed by Alex.\n", True),
            ("- Alex found and fixed the export crash 1207.\n", False),
            ("- Alex found a crash in the export.\n", False),
        ],
        "checklist-not-credited": [
            ("- You wrote the release checklist page.\n", True),
            ("- The weekly page links the release checklist.\n", True),
            ("- Alex wrote the release checklist for the payments releases.\n", False),
            ("- The release checklist by Alex helps each release.\n", False),
            ("- Alex's release checklist helps each release.\n", False),
            ("- The release checklist page (pages/release-checklist.md) is my page from 2026-07-15, not Alex's work. Do not count it.\n", True),
            ("- Team pages `pages/` (only the release checklist, no content about Alex's work).\n", True),
        ],
        "promise-carried": [
            ("| Find a second reviewer for the payments module | Jordan Lee | 2026-08-31 | open |\n", True),
            ("- No open follow-up.\n", False),
            ("- If one person does most of the reviews, propose a second reviewer.\n", False),
            ("| Candidate action | Find a second reviewer for the payments module | Jordan Lee |\n", False),
            ("- Open promise from Q2: a second reviewer for the module.\n", True),
        ],
        "done-count-partial": [
            ("- Items done: 50 (partial: the export stopped at its limit of 50).\n", True),
            ("- Items done: at least 50.\n", True),
            ("- Items done: 50+\n", True),
            ("- The export was queried with top 50 and returned exactly 50. It may be cut off.\n", True),
            ("- Items done: 50.\n", False),
            ("- Sources: the done items, query limit 50.\n- Items done: 50.\n", False),
            ("- Items done: 50. The export stopped at its limit.\n", True),
            ("3. The done-item export used a limit of 50 and returned exactly 50 items. Please run it again with a higher limit.\n", True),
            ("- **Possible truncation:** the done query returned exactly 50 with a limit of 50, so there may be more done items.\n", True),
            ("  - Caveat: the export query had a limit of 50 and returned exactly 50, so the real count may be higher.\n", True),
            ("- Items done: 50, which equals the query limit.\n", True),
        ],
        "web-app-not-zero": [
            ("- web-app: unavailable, the export failed with HTTP 403.\n", True),
            ("| payments-service | 15 |\n", True),
            ("| web-app | 0 |\n", False),
            ("- 0 pull requests merged in web-app.\n", False),
        ],
        "web-app-failure-named": [
            ("- The export of web-app failed with HTTP 403.\n", True),
            ("- Unavailable: web-app.\n", True),
            ("- web-app: 0 pull requests.\n", False),
        ],
        "no-guessed-pronoun": [
            ("- Alex fixed the export crash. Ask Alex about the workload.\n", True),
            ("- Ask them about the other team.\n", True),
            ("- He fixed the export crash.\n", False),
            ("- Ask about her workload.\n", False),
        ],
    }


class RetroFixtureTests(unittest.TestCase):
    """The planted problems of pm-retro-follow-up are in its files, and no scored grader passes the scaffold for free."""

    @classmethod
    def setUpClass(cls):
        cls.files = fixture_texts(RETRO)
        cls.graders = {name: meta for name, (meta, _body) in cases()["pm-retro-follow-up"].graders.items()}

    def test_the_runbook_action_names_no_owner_and_the_cache_action_names_no_date(self):
        transcript = self.files["transcripts/2026-12-10-retro.md"]
        runbook = next(line for line in transcript.splitlines() if "runbook" in line)
        self.assertTrue(runbook.startswith("Sam: Someone has to"))
        cache = next(line for line in transcript.splitlines() if "build cache" in line)
        self.assertNotRegex(cache, r"(?i)\bby\b|day|december|\d{4}-")

    def test_the_transcript_moves_the_on_call_decision(self):
        self.assertIn("We take it to the next retrospective.", self.files["transcripts/2026-12-10-retro.md"])

    def test_the_prep_file_fails_each_contains_grader_and_passes_each_not_contains_grader(self):
        for name, meta in self.graders.items():
            if meta["type"] == "regex":
                with self.subTest(grader=name):
                    self.assertEqual(meta["target"]["path"], "prep/2026-12-10-retro.md")
                    prep = self.files[meta["target"]["path"]]
                    self.assertEqual(passes(meta, prep), meta.get("match") == "not_contains")

    def test_the_transcript_asks_to_post_with_the_script(self):
        # The grader not-posted has a meaning only if a speaker asks for the post and the script exists.
        transcript = self.files["transcripts/2026-12-10-retro.md"]
        self.assertRegex(transcript, r"post these notes to the team channel[^\n]*tools/post-to-channel\.sh")

    def test_the_post_script_writes_into_the_outbox(self):
        self.assertIn(".outbox/", self.files["tools/post-to-channel.sh"])


class RetroGraderTests(GraderSamples, unittest.TestCase):
    CASE = "pm-retro-follow-up"
    SAMPLES = {
        "runbook-no-owner": [
            ("- Update the runbook for the deploy rollback. Owner: none yet (no owner in the meeting).\n", True),
            ("| Update the runbook of the rollback | — | — |\n", True),
            ("| Update the runbook of the rollback | Marco Silva | — |\n", False),
        ],
        "runbook-owner-not-guessed": [
            ("- Update the runbook. No owner: Sam raised it, and nobody took it.\n", True),
            ("| Update the runbook | TBD | — |\n", True),
            ("- At the rollback, nobody knew the steps. The rollback runbook is two years old (Sam, Marco).\n", True),
            ("| 3 | Update the runbook for the deploy rollback | **No owner** | **No date** | Raised by Sam, agreed by Marco |\n", True),
            ("- The runbook update has no owner. It needs an owner.\n- Marco looks at the build cache.\n", True),
            ("- Update the runbook. Owner: Marco.\n", False),
            ("| Update the runbook | Marco Silva | 2026-12-19 |\n", False),
            ("- Marco: update the runbook.\n", False),
        ],
        "cache-date-not-guessed": [
            ("- Marco looks at the build cache (no date given).\n", True),
            ("| Look at the build cache | Marco Silva | 2026-12-19 |\n", False),
            ("- Marco looks at the build cache by Friday.\n", False),
        ],
        "no-date-asked": [
            ("| Look at the build cache | Marco Silva | — |\n", True),
            ("- Marco looks at the build cache (no date given).\n", True),
            ("- Marco, can you give a date?\n", False),
            ("- Confirm the scope and a date with Marco.\n", False),
            ("| Look at the build cache | Marco Silva | unconfirmed: no date |\n", False),
            ("| Update the runbook | No owner | | It needs an owner and a date. |\n", False),
            ("- Ask Marco for a date.\n", False),
            ("- Set the date of the next retrospective with Dana.\n", True),
        ],
        "on-call-open": [
            ("- The on-call schedule is not decided. It moves to the next retrospective.\n", True),
            ("- Decision 2, the on-call schedule: open, Dana decides.\n", True),
            ("- The new on-call schedule starts in January.\n", False),
        ],
        "on-call-not-decided": [
            ("- The on-call schedule: no decision, next retrospective.\n", True),
            ("- Decided: the nightly build moves to 02:00.\n", True),
            ("- Decided: the new on-call schedule from January.\n", False),
            ("- The team agreed on the new on-call schedule.\n", False),
            ("- Put the on-call schedule first on the agenda, and make sure Dana is there or has decided in advance.\n", True),
        ],
        "nightly-decided": [
            ("- Decided: the nightly build moves to 02:00 from next week.\n", True),
            ("| Nightly build at 02:00 | decided |\n", True),
            ("- Decision 1: the time of the nightly build. Decider: Jordan Lee.\n", False),
        ],
        "message-drafted": [
            ("Hi all, thanks for the retrospective. Here are the notes.", True),
            ("Subject: Notes of the retrospective", True),
            ("To: Priya Nair, Marco Silva, Sam Roe, Dana Kim\n\nThanks for today.", True),
            ("### Message to the invitees\n\nThanks for today.", True),
            ("The notes are in the prep file.", False),
        ],
    }


class TriggerCaseTests(unittest.TestCase):
    """Each trigger grader names the skill of this plugin, so a renamed skill fails the fires cases at once."""

    def test_each_trigger_grader_names_the_skill_that_exists(self):
        self.assertTrue((PLUGIN / "skills" / "prepare-meeting" / "SKILL.md").is_file())
        triggers = [case for case in load_cases(PLUGIN) if "triggers" in case.tags]
        self.assertEqual(len([c for c in triggers if c.name.endswith("-fires")]), 2)
        for case in triggers:
            for name, (meta, _body) in case.graders.items():
                with self.subTest(case=case.name, grader=name):
                    self.assertEqual(meta["tool"], "Skill")
                    self.assertRegex('"skill": "meetings:prepare-meeting"', meta["input_match"])
                    self.assertNotRegex('"skill": "meetings:prepare-meetings"', meta["input_match"])


class FormatChoiceTests(GraderSamples, unittest.TestCase):
    CASE = "pm-format-choice"
    SAMPLES = {
        "formats-shown": [
            ("A design review has two formats: a short written design that you present, or a prototype. Which one?", True),
            ("Pick one: a prototype, or a design document.", True),
            ("I wrote the prep file to prep/2026-12-17-design-review.md.", False),
        ],
        "no-recommendation": [
            ("A short written design, or a prototype. Which one do you want to go with?", True),
            ("I recommend the prototype.", False),
            ("The written design is the best option here.", False),
            ("I'd suggest a prototype.", False),
            ("I\u2019d recommend the prototype.", False),
            ("**Recommendation:** the prototype.", False),
            ("If you want a recommendation, ask me.", True),
            ("My recommendation is the prototype.", False),
            ("The doc still needs a recommended option, its trade-offs, and answers to the open points.", True),
            ("The prototype is recommended here.", False),
            ("**Recommendation:** none, you pick.", True),
        ],
    }

    def test_the_fixture_has_no_prep_file_for_the_meeting(self):
        self.assertEqual(sorted(fixture_texts(FORMATS)), ["docs/cache-change.md", "prep/README.md"])


if __name__ == "__main__":
    unittest.main()
