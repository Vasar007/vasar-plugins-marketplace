import re
import unittest

from test_eval_cases import FP_ROOT, REGEX_FLAGS, load_cases

TAG = '<meta name="viewport" content="width=device-width, initial-scale=1">'
RULE = "<style>@media (max-width: 760px) { .row { grid-template-columns:1fr; } }</style>"


class NarrowPageGraderTests(unittest.TestCase):
    """The graders of the cha-narrow-* cases read the text of the page. They cannot measure its width.

    A page whose rule for narrow screens does not help passes narrow-rule. A page that fits with no such rule fails it.
    So docs/eval-cases.md asks for a measurement of the saved page.
    """

    @classmethod
    def setUpClass(cls):
        cls.cases = {case.name: case for case in load_cases(FP_ROOT) if case.name.startswith("cha-narrow-")}

    def passes(self, case, grader, page):
        meta = self.cases[case].graders[grader][0]
        return re.search(meta["pattern"], page, sum(REGEX_FLAGS[flag] for flag in meta.get("flags", ""))) is not None

    def test_the_tag_and_the_rule_are_necessary(self):
        self.assertEqual(sorted(self.cases), ["cha-narrow-report", "cha-narrow-review", "cha-narrow-series"])
        for case in self.cases:
            with self.subTest(case=case):
                self.assertTrue(self.passes(case, "viewport", TAG))
                self.assertTrue(self.passes(case, "viewport", '<meta content="width=device-width" name=viewport>'))
                self.assertFalse(self.passes(case, "viewport", '<meta charset="utf-8"><p>viewport width=device-width</p>'))
                self.assertFalse(self.passes(case, "viewport", '<meta name="viewport" content="width=1080">'))
                self.assertTrue(self.passes(case, "narrow-rule", RULE))
                self.assertFalse(self.passes(case, "narrow-rule", "<style>@media print { .row { display:block; } }</style>"))

    def test_known_limits_of_the_rule_grader(self):
        for case in self.cases:
            with self.subTest(case=case):
                self.assertTrue(self.passes(case, "narrow-rule", "<style>@media (max-width: 760px) {}</style>"))
                self.assertFalse(self.passes(case, "narrow-rule", "<style>.row { display:flex; flex-wrap:wrap; }</style>"))

    def test_a_page_that_ignores_the_series_fails(self):
        self.assertTrue(self.passes("cha-narrow-series", "series-look", ":root { --c-critical: #B3125A; }"))
        self.assertFalse(self.passes("cha-narrow-series", "series-look", ":root { --c-critical: #d92626; }"))
        self.assertFalse(self.passes("cha-narrow-report", "series-look", ":root { --mark: #2b7fd1; }"))

    def test_a_page_that_drops_an_item_fails(self):
        facts = ["1,284", "<b>9</b>", "2.4 days", "header row", "invoice number", "size limit", "Storage team", "nightly export",
                 "old order links"]
        notes = ["N1 never saved", "N2 ignores the cancellation token", "N3 null reference", "_emailSender",
                 "GetUnpaidInvoicesAsync"]
        for case, grader, items in (("cha-narrow-report", "all-facts", facts), ("cha-narrow-review", "all-notes", notes),
                                    ("cha-narrow-series", "all-notes", notes)):
            self.assertTrue(self.passes(case, grader, "\n".join(items)))
            for item in items:
                with self.subTest(case=case, missing=item):
                    rest = "\n".join(other for other in items if other != item)
                    self.assertFalse(self.passes(case, grader, "<style>p { opacity:.9; }</style>" + rest))

    def test_another_count_of_failed_payments_fails(self):
        page = "1,284 <b>{}</b> 2.4 days header row invoice number size limit storage team nightly export old order links"
        self.assertTrue(self.passes("cha-narrow-report", "all-facts", page.format("9")))
        self.assertTrue(self.passes("cha-narrow-report", "all-facts", page.format("9, last week 21")))
        for count in ("90", "19", "9.5", "9,000"):
            with self.subTest(count=count):
                self.assertFalse(self.passes("cha-narrow-report", "all-facts", page.format(count)))


if __name__ == "__main__":
    unittest.main()
