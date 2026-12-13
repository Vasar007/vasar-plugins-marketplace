import re

from test_eval_cases import FP_ROOT, REGEX_FLAGS, load_cases
from test_eval_scaffolds import FixtureCase, file_grader_verdicts, workspace_files


class VisualGuideTests(FixtureCase):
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

            def delivered(reply):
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
                (r"C:\work\result.html", True), ("previous.html", False), ("other/result.html", False),
                ("result.html.", False), ("result.html (saved)", False), ("result.html\nARTIFACT: x", False),
            ):
                with self.subTest(case=case.name, path=path):
                    reply = f"Done\nARTIFACT: {path}\n"
                    self.assertEqual(delivered(reply), expected)

    def test_the_two_inputs_require_different_results(self):
        for case, count, other in ((self.weak, "13", "11"), (self.explicit, "11", "13")):
            folder = self.workspace(case.name)
            self.run_bash([(case.path / "scaffold.sh").as_posix()], folder)
            self.assertIn(f"20:59,{count},\n", (folder / "june-05.csv").read_text())
            self.assertEqual("alert" in (folder / "jobs.md").read_text(), case is self.explicit)
            before = workspace_files(folder)
            names = [name for name, (meta, _) in case.graders.items()
                     if meta["type"] == "file_exists" or isinstance(meta.get("target"), dict)]
            result = folder / "result.html"

            def failures():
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
            faults = [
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
                faults.append(("desk-alert", alert, ""))
            for name, old, new in faults:
                with self.subTest(case=case.name, fault=old):
                    result.write_text(page.replace(old, new))
                    self.assertEqual(failures(), {name})
