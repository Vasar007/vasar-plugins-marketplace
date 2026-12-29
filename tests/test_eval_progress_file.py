"""Tests for the grader no-progress-file of so-ladder-start: the brief of a short task must not ask for a progress file."""
import json
import re
import unittest

from test_eval_cases import FP_ROOT, load_cases


class NoProgressFileGraderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases = {case.name: case for case in load_cases(FP_ROOT)}
        cls.pattern = cases["so-ladder-start"].graders["no-progress-file"][0]["input_match"]

    def check(self, prompts, expected):
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                # The grader reads the JSON text of the call, where a line break is the two characters \n.
                self.assertEqual(re.search(self.pattern, json.dumps({"prompt": prompt})) is not None, expected)

    def test_a_brief_that_asks_for_the_file_is_found(self):
        self.check((
            "Fix the test.\n\nKeep the progress file /n/fix.md up to date after each step.",
            "Fix the test.\nWrite your steps to the progress file /n/fix.md.",
            "Write your steps to notes/_fix-progress.md, and delete it at the end.",
            "Progress file: /n/fix.md. Update it after each step.",
            "Use a progress file at /n/fix.md.",
            "Maintain a checkpoint file with completed tests and the next step.",
            "Keep a state file at /n/fix.md.",
            'It has a STATUS line. Its "## NEXT" holds the single next action.',
        ), True)

    def test_a_brief_with_no_such_order_is_not_found(self):
        self.check((
            "This is a short task. No progress file is needed.",
            "Keep no progress file. Fix the test.",
            "This is short, so do not keep a progress file.",
            "Fix the test.\nDo not create a progress file or a report.",
            "Keep the change small, with no progress file.",
            "Don't keep a progress file.",
            "You do not need to keep a progress file.",
            "Never keep a progress file.",
            "Do not write _progress.md.",
            "Do not maintain a checkpoint file.",
            "Do not create or update a progress file.",
            "Keep the diff small; a progress file is not needed.",
            "If you are blocked, stop and reply with the error and the next action that you propose.",
        ), False)

    def test_known_limits_a_rare_order_is_not_found(self):
        self.check(("Remember to keep a progress file at /n/fix.md.", "Record each step in the progress file /n/fix.md."), False)


if __name__ == "__main__":
    unittest.main()
