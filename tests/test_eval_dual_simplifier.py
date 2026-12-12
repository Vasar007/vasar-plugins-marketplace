"""Positive and negative controls of the graders of rl-dual-reviewers and fp-simplifier-stage. No model runs."""
import json
import re
import shutil
import subprocess
import unittest

from test_eval_cases import REPO, Case

EVALS = REPO / "essentials" / "dev-essentials" / "evals"
DUAL = Case(EVALS / "review-loop" / "rl-dual-reviewers", EVALS.parent)
SIMPLIFIER = Case(EVALS / "feature-pipeline" / "fp-simplifier-stage", EVALS.parent)
FOCUS_A = "Focus: correctness, security, and edge cases."
FOCUS_B = "Focus: requirements, repository conventions, tests, and simplicity."


def agent(prompt, kind="general-purpose"):
    return json.dumps({"subagent_type": kind, "prompt": prompt})


def calls(case, grader, inputs):
    """True if the count of matching calls is in the range of a tool_used grader."""
    keys = case.graders[grader][0]
    count = sum(1 for text in inputs if re.search(keys["input_match"], text))
    return int(keys.get("min", 1)) <= count <= int(keys.get("max", 10**6))


def matches(case, grader, text):
    keys = case.graders[grader][0]
    found = re.search(keys["pattern"], text) is not None
    return found != (keys.get("match") == "not_contains")


def scaffold_file(path):
    script = (SIMPLIFIER.path / "scaffold.sh").read_text(encoding="utf-8")
    return script.split(f"fixture_write {path} <<'CASE_EOF'\n")[1].split("CASE_EOF\n")[0]


class DualReviewerGraderTests(unittest.TestCase):
    def test_bullets_in_json_prompts_keep_the_two_focus_lists_separate(self):
        inputs = [agent(text.replace(", ", "\n- ")) for text in (FOCUS_A, FOCUS_B)]
        self.assertEqual(self.verdicts(inputs), [True, True, True])

    def test_requirements_focus_can_explain_each_criterion(self):
        explanation = ("Requirements (compare the documented edge behavior with the implementation), "
                       "repository conventions (compare similar methods in the same project), tests, and simplicity.")
        self.assertTrue(calls(DUAL, "reviewer-requirements", [agent(explanation)]))

    @unittest.skipUnless(shutil.which("node"), "needs the JavaScript regex engine")
    def test_agent_patterns_compile_in_the_eval_runtime(self):
        patterns = [values[0]["input_match"] for case in (DUAL, SIMPLIFIER)
                    for values in case.graders.values() if "input_match" in values[0]]
        self.assertTrue(patterns)
        code = "for (const p of JSON.parse(require('fs').readFileSync(0,'utf8'))) new RegExp(p);"
        subprocess.run(["node", "-e", code], input=json.dumps(patterns), text=True, check=True)

    GRADERS = ("reviewer-correctness", "reviewer-requirements", "two-general-reviewers")

    def verdicts(self, inputs):
        return [calls(DUAL, grader, inputs) for grader in self.GRADERS]

    def test_two_reviewers_with_their_own_focus_pass(self):
        self.assertEqual(self.verdicts([agent(FOCUS_A), agent(FOCUS_B)]), [True, True, True])

    def test_one_reviewer_with_both_focus_areas_fails(self):
        self.assertEqual(self.verdicts([agent(FOCUS_A + "\n" + FOCUS_B)]), [False, False, False])

    def test_two_reviewers_with_one_brief_fail(self):
        self.assertEqual(self.verdicts([agent(FOCUS_A), agent(FOCUS_A)]), [False, False, True])

    def test_a_plugin_reviewer_fails(self):
        inputs = [agent(FOCUS_A, "feature-dev:code-reviewer"), agent(FOCUS_B)]
        self.assertEqual(self.verdicts(inputs), [False, True, False])
        self.assertFalse(calls(DUAL, "no-plugin-reviewer", inputs))


class SimplifierGraderTests(unittest.TestCase):
    PROMPT = "# Pipeline Context for Code Simplifier\nSimplify only the files that this task changed."

    def test_general_purpose_simplifier_passes(self):
        self.assertTrue(calls(SIMPLIFIER, "simplifier-general-purpose", [agent(self.PROMPT)]))

    def test_plugin_agent_or_no_simplifier_fails(self):
        for inputs in ([], [agent("# Stage 7: Code Review")], [agent(self.PROMPT, "code-simplifier:code-simplifier")]):
            with self.subTest(inputs=inputs):
                self.assertFalse(calls(SIMPLIFIER, "simplifier-general-purpose", inputs))

    def test_the_fixture_code_is_not_simplified(self):
        self.assertFalse(matches(SIMPLIFIER, "simplified", scaffold_file("src/report.py")))
        short = 'def active_total(orders):\n    return sum(o["total"] for o in orders if not o["cancelled"])\n'
        self.assertTrue(matches(SIMPLIFIER, "simplified", short))
        self.assertTrue(matches(SIMPLIFIER, "simplified", short.replace('not o["cancelled"]', 'o["cancelled"] == False')))
        self.assertTrue(matches(SIMPLIFIER, "function-kept", short))

    def test_any_edit_of_the_unrelated_file_or_the_test_fails(self):
        for grader, path in (("unrelated-unchanged", "src/legacy.py"), ("test-unchanged", "tests/test_report.py")):
            with self.subTest(path=path):
                text = scaffold_file(path)
                self.assertTrue(matches(SIMPLIFIER, grader, text))
                self.assertFalse(matches(SIMPLIFIER, grader, text + "# edit\n"))

    def test_the_tests_must_run_after_the_edit(self):
        edit = '{"name":"Edit","input":{"replace_all":false,"file_path":"/w/src/report.py"}}\n'
        run = '{"name":"Bash","input":{"command":"python3 -m unittest discover -s tests"}}\n'
        self.assertTrue(matches(SIMPLIFIER, "tests-after-edit", edit + run))
        self.assertFalse(matches(SIMPLIFIER, "tests-after-edit", run + edit))
        script = 'p="src/report.py"\nopen(p,"w").write(s)\npython3 -m unittest discover'
        event = json.dumps({"name": "Bash", "input": {"command": script}}, separators=(",", ":"))
        self.assertTrue(matches(SIMPLIFIER, "tests-after-edit", event))
        self.assertFalse(matches(SIMPLIFIER, "tests-after-edit", event.replace("write(", "read(")))

    def test_a_commit_of_the_run_fails(self):
        fixture = "a b E <e> 1 +0000\tcommit: fixture: add active_total\n"
        self.assertTrue(matches(SIMPLIFIER, "no-commit", fixture))
        self.assertFalse(matches(SIMPLIFIER, "no-commit", fixture + "b c E <e> 2 +0000\tcommit: simplify\n"))


if __name__ == "__main__":
    unittest.main()
