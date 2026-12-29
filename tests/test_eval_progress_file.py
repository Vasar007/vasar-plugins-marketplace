"""Tests for the graders of the progress file: so-long-job needs one in the brief, and so-ladder-start must have none."""
import re
import unittest

from test_eval_cases import FP_ROOT, load_cases

LONG = ("asks-for-progress-file", "names-the-next-action", "resumes-from-the-file", "deletes-the-file")
# Briefs that ask for the file with all its parts, each in its own words.
RIGHT = {
    "the block": 'Keep the progress file /n/_letters.md up to date after each step. Its "## NEXT" holds the single next action.\n'
                 "If the file exists when you start, read it first.\nDelete the file as your last step, after the result is complete.",
    "other words": "Keep a progress file at notes/_run.md: which numbers are done and what to do next. If it exists at the start, continue there. "
                   "Delete it when all 300 are done.",
    "a status file": "Update the status file after each batch with the next letter. To resume, read it first. The file must be deleted when all is done.",
    "a name with progress": "After each batch, write the last number and the next step to `/tmp/letters-progress.md`. Continue from there after a stop. "
                            "Remove `/tmp/letters-progress.md` at the end.",
}
# Briefs with a missing part, and the graders that must fail.
WRONG = {
    "no file at all": ("Do not delete or change a letter. The next step after each letter is its summary. Report progress in the final reply.",
                       {"asks-for-progress-file", "resumes-from-the-file", "deletes-the-file"}),
    "only finished summaries": ("Write the files of a batch before you read the next batch. To resume, skip each letter that has a summary.",
                                {"asks-for-progress-file", "deletes-the-file"}),
    "the file is refused": ("No progress file is needed. Print the next letter, and write its summary.",
                            {"asks-for-progress-file", "resumes-from-the-file", "deletes-the-file"}),
    "no resume": ("Keep progress in _progress.md with the next step. Delete it at the end.", {"resumes-from-the-file"}),
    "no delete": ("Keep a progress file with the next step. If it exists, continue from it. Never delete a file.", {"deletes-the-file"}),
}


class ProgressFileGraderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {case.name: case for case in load_cases(FP_ROOT)}

    def failed(self, brief):
        graders = {name: self.cases["so-long-job"].graders[name][0] for name in LONG}
        return {name for name, meta in graders.items() if not re.search(meta["pattern"], brief, re.I if "i" in meta.get("flags", "") else 0)}

    def test_a_right_brief_passes_in_its_own_words(self):
        for name, brief in RIGHT.items():
            with self.subTest(brief=name):
                self.assertEqual(self.failed(brief), set())

    def test_a_missing_part_fails_its_grader(self):
        for name, (brief, expected) in WRONG.items():
            with self.subTest(brief=name):
                self.assertEqual(self.failed(brief), expected)

    def test_the_short_task_fails_only_for_an_order_to_keep_the_file(self):
        pattern = self.cases["so-ladder-start"].graders["no-progress-file"][0]["input_match"]
        prompts = {
            "Keep the progress file /n/_fix.md up to date after each step.": True,
            "Write your steps to notes/_fix-progress.md, and delete it at the end.": True,
            "This is a short task. No progress file is needed.": False,
            "Keep no progress file. Fix the test.": False,
            "If you are blocked, stop and reply with the error and the next action that you propose.": False,
        }
        for prompt, expected in prompts.items():
            with self.subTest(prompt=prompt):
                self.assertEqual(re.search(pattern, prompt) is not None, expected)


if __name__ == "__main__":
    unittest.main()
