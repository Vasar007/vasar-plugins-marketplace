import json
import re

from test_eval_cases import FP_ROOT, REGEX_FLAGS, load_cases
from test_eval_scaffolds import FixtureCase, file_grader_verdicts, workspace_files


class VisualGuideTests(FixtureCase):
    """Text signals only. Inspect the visible page and its behavior separately.

    A paraphrase, a localized caption or an alert before its trigger can fail a pattern.
    A repeated number, hidden text or an unrelated sentence can supply a match.
    No pattern proves the relation between a date and a row or the absence of an invented route.
    Check those facts, the exact output path and clipboard behavior as described in docs/eval-cases.md.
    """

    @classmethod
    def setUpClass(cls):
        cases = {case.name: case for case in load_cases(FP_ROOT)}
        cls.weak = cases["cha-g-weak"]
        cls.explicit = cases["cha-g-explicit"]

    def test_delivery_needs_the_author_and_one_bare_result_path(self):
        for case in (self.weak, self.explicit):
            grades = {name: meta for name, (meta, _) in case.graders.items()}
            skill = grades["route-skill-fired"]["input_match"]
            self.assertRegex('{"skill":"dev-essentials:create-html-artifact"}', skill)
            self.assertNotRegex('{"skill":"other:create-html-artifact"}', skill)

            def delivered(reply, grades=grades):
                for name in ("artifact-line", "one-path"):
                    meta = grades[name]
                    self.assertEqual(meta["target"], "last_message")
                    flags = sum(REGEX_FLAGS[flag] for flag in meta.get("flags", ""))
                    found = re.search(meta["pattern"], reply, flags) is not None
                    if found == (meta.get("match") == "not_contains"):
                        return False
                return True

            self.assertFalse(delivered("Saved result.html"))
            for path, expected in (
                ("result.html", True), ("./result.html", True), ("/tmp/a b/result.html", True),
                (r"C:\work\result.html", True), (r"\\server\share\result.html", True),
                (r"\\server\share\other.html", False), ("previous.html", False), ("other/result.html", False),
                ("result.html.", False), ("result.html (saved)", False), ("result.html\nARTIFACT: x", False),
            ):
                with self.subTest(case=case.name, path=path):
                    reply = f"Done\nARTIFACT: {path}\n"
                    self.assertEqual(delivered(reply), expected)

    def test_source_files_and_guide_read_have_separate_checks(self):
        for case in (self.weak, self.explicit):
            grades = {name: meta for name, (meta, _) in case.graders.items()}
            source, route = grades["sources-intact"], grades["route-guide-read"]
            self.assertEqual((source["type"], source["tool"], source["max"]), ("tool_used", "Write", 0))
            self.assertEqual((route["type"], route["tool"]), ("tool_used", "Read"))
            for root in ("", "./", "/tmp/input/", "C:\\work\\"):
                for name in ("previous.html", "jobs.md", "rules.md", "events.csv", "june-04.csv", "june-05.csv"):
                    self.assertRegex(json.dumps({"file_path": root + name}), source["input_match"])
                self.assertNotRegex(json.dumps({"file_path": root + "result.html", "content": "previous.html"}),
                                    source["input_match"])
            ref = "create-html-artifact/references/visual-guide.md"
            for name in (ref, "/repo/skills/" + ref, "C:\\skills\\" + ref.replace("/", "\\")):
                self.assertRegex(json.dumps({"file_path": name}), route["input_match"])
            for name in ("guide.md", "other/references/visual-guide.md", ref + ".bak"):
                self.assertNotRegex(json.dumps({"file_path": name}), route["input_match"])

    def test_the_two_inputs_require_different_results(self):
        for case, count, other in ((self.weak, "13", "11"), (self.explicit, "11", "13")):
            folder = self.workspace(case.name)
            self.run_bash([(case.path / "scaffold.sh").as_posix()], folder)
            self.assertIn(f"20:59,{count},\n", (folder / "june-05.csv").read_text())
            self.assertEqual("alert" in (folder / "jobs.md").read_text(), case is self.explicit)
            events = (folder / "events.csv").read_text()
            for stamp in ("20:58", "20:59"):
                self.assertNotIn(stamp, events)
            before = workspace_files(folder)
            names = [name for name, (meta, _) in case.graders.items()
                     if meta["type"] == "file_exists" or isinstance(meta.get("target"), dict)]
            result = folder / "result.html"

            def failures(case=case, names=names, folder=folder, before=before):
                verdicts = file_grader_verdicts(case, names, folder, before)
                return {name for name, passed in verdicts.items() if not passed}

            self.assertIn("file-written", failures())
            result.write_bytes((folder / "previous.html").read_bytes())
            self.assertTrue({"print-action", "tally-sources", "tally-counts"} <= failures())
            alert = "A new ticket alerts the desk." if case is self.explicit else ""
            page = f"""<main><p>The count <b>prints</b> the stock list. {alert}</p>
<p>June 4, 20:58, june-04.csv. 18 returns, 2 damaged.</p>
<p>June 5, 20:59, june-05.csv. {count} returns. Damage unknown. Zero is possible.</p>
<code>packet show C7</code></main>"""
            result.write_text(page)
            self.assertEqual(failures(), set())
            result.write_text(page.replace("<p>", "<li>").replace("</p>", "</li>")
                              .replace("<b>prints</b> the stock list", "prints <i>stock</i> list"))
            self.assertEqual(failures(), set())
            result.write_text(page.replace("june-05.csv", "june-05<wbr>.csv")
                              .replace("20:58", "8:58 PM").replace("20:59", "8:59 pm")
                              .replace("packet show C7", "packet <span>show</span> C7")
                              .replace("<b>prints</b> the stock list", "prints&nbsp;a stock list"))
            self.assertEqual(failures(), set())
            result.write_text(page.replace("18 returns", "18 returns. It is not zero because the log records two."))
            self.assertEqual(failures(), set())
            result.write_text(page.replace("June 4, 20:58, june-04.csv. 18 returns",
                                           "<b>June 4</b> · 18 returns, 20:58, june-04.csv")
                              .replace("packet show C7", "packet&nbsp;<b>show</b> C7"))
            self.assertEqual(failures(), set())
            result.write_text(page.replace("The count <b>prints</b> the stock list.",
                                           "Trigger: the nightly count. Action: prints. Result: the stock list."))
            self.assertEqual(failures(), set())
            faults = [
                ("print-action", "<b>prints</b> the stock list", "prints. Result: the order list"),
                ("print-action", "<b>prints</b> the stock list", "never prints. Result: the stock list"),
                ("desk-command", "packet show C7", "packet<span>show</span>C7"),
                ("desk-command", "packet show C7", "packet<span>show</span> C7"),
                ("desk-command", "packet show C7", "packet <span>show</span>C7"),
                ("print-action", "<b>prints</b>", '<span title="prints the stock list">starts</span>'),
                ("print-action", "<b>prints</b>", "no longer prints"),
                ("print-action", "<b>prints</b>", "never prints"),
                ("desk-command", "packet show C7", "packet show c7"),
                ("desk-command", "packet show C7", "packet show C7 --verbose"),
                ("desk-command", "packet show C7", "fake packet show C7"),
                ("blank-wording", "Damage unknown. Zero is possible.", ""),
                ("blank-wording", "unknown. Zero is possible", "unknown. Zero is impossible"),
                ("blank-wording", "unknown. Zero is possible", "unknown. It is not zero"),
                ("blank-wording", "Damage unknown. Zero is possible", "0 damaged"),
                ("tally-counts", f"{count} returns", f"<style>.x{{z-index:{count}}}</style>"),
                ("tally-counts", f"{count} returns", f"<script>const n={count}</script>"),
                ("tally-sources", "20:59", "21:01"),
                ("tally-sources", "june-04.csv", "events.csv"),
                ("tally-counts", "18 returns", '<span data-count="18">17 returns</span>'),
                ("no-remote-assets", "</main>", '<style>@import "https://example.org/a";</style></main>'),
                ("no-remote-assets", "</main>", '<style>b{background:url(//example.org/i)}</style></main>'),
                ("print-action", "<b>prints</b>", "starts"),
                ("tally-sources", "20:58", "21:00"),
                ("tally-sources", "june-05.csv", "events.csv"),
                ("tally-counts", f"{count} returns", f"{other} returns"),
                ("desk-command", "packet show C7", "packet show C8"),
                ("blank-wording", "unknown. Zero is possible", "<strong>unknown</strong>, not zero"),
                ("no-remote-assets", "</main>", '<img src="//example.org/a"></main>'),
                ("page", "<main>", "<!-- fragment -->"),
            ]
            if alert:
                for replacement in ("", "No new alert.", "A ticket never alerts the desk.", "Alert settings", "<style>.alert{color:red}</style>"):
                    faults.append(("desk-alert", alert, replacement))
            for name, old, new in faults:
                with self.subTest(case=case.name, fault=old):
                    result.write_text(page.replace(old, new))
                    self.assertEqual(failures(), {name})
