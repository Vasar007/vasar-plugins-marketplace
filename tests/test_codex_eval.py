"""Tests of tools/codex_eval.py. No test starts codex or calls a model."""
import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

from support import REPO, load_module
from testkit import ScratchCase

codex_eval = load_module("codex_eval", REPO / "tools" / "codex_eval.py")

ALPHA = ["Write the alpha report from the notes of the user.",
         "Put each open question at the end of the report.",
         "Never change a file of the project for this report."]
BETA = ["Plan the beta release from the list of merged changes.",
        "Ask the user before you choose the version number.",
        "Write the release plan into the notes of the task."]
FIRES = "type: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?{}\"'"
NOT_FIRED = FIRES + "\nmin: 0\nmax: 0\narm: both"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def command_event(output, command="pwsh -Command 'Get-Content SKILL.md'", code=0):
    # The shape that codex exec 0.177.3 printed for a shell read.
    return {"type": "item.completed", "item": {"id": "item_0", "type": "command_execution", "command": command,
                                               "aggregated_output": output, "exit_code": code,
                                               "status": "failed" if code else "completed"}}


def stream(*items, message="done", end=True):
    events = [{"type": "thread.started", "thread_id": "t"}, {"type": "turn.started"}, *items,
              {"type": "item.completed", "item": {"id": "item_9", "type": "agent_message", "text": message}}]
    if end:
        events.append({"type": "turn.completed", "usage": {"input_tokens": 2, "output_tokens": 2}})
    return "".join(json.dumps(event) + "\n" for event in events)


class CodexEvalCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.plugin = self.tmp / "plugin"
        for name, body in (("alpha", ALPHA), ("beta", BETA)):
            write(self.plugin / "skills" / name / "SKILL.md",
                  f"---\nname: {name}\ndescription: The {name} skill.\n---\n\n" + "\n".join(body) + "\n")
        self.add_case("alpha-fires", fires=FIRES.format("alpha"), other=NOT_FIRED.format("beta"))

    def add_case(self, name, extra="", **graders):
        folder = self.plugin / "evals" / "triggers" / name
        write(folder / "prompt.md", f"---\ntags: [triggers]\nallowed_tools: [Skill, Read]\n{extra}---\n\nDo it.\n")
        for grader, text in graders.items():
            write(folder / "graders" / f"{grader}.md", f"---\n{text}\n---\n")
        return folder

    def run_main(self, *args, outputs=(), code=0):
        """Run main with a fake codex process. Return (exit code, stdout and stderr, fake)."""
        fake = mock.Mock(side_effect=[(code, out, "boom") for out in outputs])
        text = io.StringIO()
        with mock.patch.object(codex_eval, "run_codex", fake), \
                mock.patch.object(codex_eval.shutil, "which", return_value="codex"), \
                mock.patch.object(codex_eval, "home_skill_files", return_value=["/home/x/SKILL.md"]), \
                contextlib.redirect_stdout(text), contextlib.redirect_stderr(text):
            result = codex_eval.main([str(self.plugin), *args])
        return result, text.getvalue(), fake


class GradingTests(CodexEvalCase):
    def test_read_of_the_right_skill_passes_and_reports(self):
        out = self.tmp / "report.json"
        result, _, _ = self.run_main("--case", "alpha-fires", "--out", str(out),
                                     outputs=[stream(command_event("\r\n".join(ALPHA)))])
        self.assertEqual(result, 0)
        report = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(report["cases"][0]["runs"][0]["skills_read"], ["alpha"])
        self.assertIn("proxy", report["grading"])

    def test_a_script_or_a_wait_is_no_error_and_another_tool_is(self):
        read = command_event("\n".join(ALPHA))
        for tool, code in (("exec", 0), ("wait", 0), ("sleep", 0), ("view_image", 1), ("collaborationspawn_agent", 1)):
            with self.subTest(tool=tool):
                # The shape that codex exec 0.180.0 printed for a tool with no item of its own.
                calls = [{"type": f"item.{state}", "item": {"id": "item_1", "type": "tool_call", "tool": tool}}
                         for state in ("started", "completed")]
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(calls[0], read, calls[1])])
                self.assertEqual(result, code, text)
                self.assertEqual(f"tool_call {tool}" in text, code == 1, text)

    def test_a_name_in_the_answer_or_command_is_not_a_read(self):
        event = command_event(".agents/skills/alpha/SKILL.md\nname: alpha", command="rg --files alpha/SKILL.md")
        result, text, _ = self.run_main("--case", "alpha-fires",
                                        outputs=[stream(event, message="I used alpha/SKILL.md.")])
        self.assertEqual(result, 1)
        self.assertIn("expected a read of alpha", text)

    def test_one_matched_line_of_a_search_is_not_a_read(self):
        result, _, _ = self.run_main("--case", "alpha-fires", outputs=[stream(command_event(ALPHA[0]))])
        self.assertEqual(result, 1)

    def test_a_bulk_read_also_counts_for_the_skill_that_must_not_start(self):
        result, text, _ = self.run_main("--case", "alpha-fires",
                                        outputs=[stream(command_event("\n".join(ALPHA + BETA)))])
        self.assertEqual(result, 1)
        self.assertIn("expected no read of beta", text)

    def test_a_blocked_read_does_not_pass_as_not_started(self):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        event = command_event("Access to the path is denied.", command="Get-Content beta/SKILL.md")
        event["item"].update(exit_code=1, status="failed")
        result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(event)])
        self.assertEqual(result, 1)
        self.assertIn("skill reads are not known", text)
        self.assertIn("INCONCLUSIVE", text)

    def test_one_failed_run_of_two_fails_the_case(self):
        good = stream(command_event("\n".join(ALPHA)))
        result, text, _ = self.run_main("--case", "alpha-fires", "--runs", "2", outputs=[good, stream()])
        self.assertEqual(result, 1)
        self.assertIn("(1/2 runs)", text)

    def test_json_case_patterns(self):
        case = write(self.tmp / "answer.json",
                     json.dumps({"prompt": "Say it.", "required": ["READY"], "forbidden": ["sorry"]}))
        for message, wanted in (("READY", 0), ("not yet", 1), ("READY, sorry", 1)):
            result, _, _ = self.run_main("--case", str(case), outputs=[stream(message=message)])
            self.assertEqual(result, wanted, message)


class FailureTests(CodexEvalCase):
    """Each broken run fails, also when the skill reads are right."""

    def assert_run_fails(self, output, text, code=0):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        result, printed, _ = self.run_main("--case", "beta-quiet", outputs=[output], code=code)
        self.assertEqual(result, 1, printed)
        self.assertIn(text, printed)

    def test_broken_streams_and_model_errors(self):
        failed = {"type": "turn.failed", "error": {"message": "model is not available"}}
        spawned = {"type": "item.completed", "item": {"id": "i", "type": "collab_tool_call"}}
        for output, text in ((stream() + "{oops\n", "bad event"),
                             (stream(end=False), "turn.completed"),
                             (stream(failed), "model is not available"),
                             (stream({"type": "error", "message": "no access"}), "no access"),
                             (stream(spawned), "collab_tool_call"),
                             (stream(message=""), "no final answer"),
                             ("", "no final answer")):
            with self.subTest(text=text):
                self.assert_run_fails(output, text)

    def test_nonzero_exit_code(self):
        self.assert_run_fails(stream(), "exit code 3", code=3)

    def test_timeout_kills_the_process(self):
        sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
        with self.assertRaises(TimeoutError):
            codex_eval.run_codex(sleeper, "prompt", self.tmp, 1)

    def test_utf8_goes_in_and_out(self):
        echo = [sys.executable, "-c", "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read() + b'\\xff')"]
        self.assertEqual(codex_eval.run_codex(echo, "héllo ✓", self.tmp, 30)[1], "héllo ✓�")


class UnsupportedTests(CodexEvalCase):
    """An unsupported input exits with 2 before the first codex call."""

    def assert_refused(self, text, *args):
        result, printed, fake = self.run_main(*(args or ("--case", "bad")))
        self.assertEqual(result, 2, printed)
        self.assertIn(text, printed)
        fake.assert_not_called()

    def test_graders_that_the_runner_cannot_grade(self):
        for grader, text in (
                (FIRES.format("alpha").replace("tool: Skill", "tool: Agent"), "tool_used grader of the Skill"),
                ("type: llm", "tool_used grader of the Skill"),
                (NOT_FIRED.format("gamma"), "not a skill of this plugin"),
                (NOT_FIRED.format("(?:alpha|gamma)"), "input_match"),
                (FIRES.format("alpha") + "\nmax: 2", "max 0")):
            with self.subTest(text=text, grader=grader):
                self.add_case("bad", grader=grader)
                self.assert_refused(text)

    def test_scaffold_other_plugin_and_unknown_key(self):
        folder = self.add_case("bad", fires=FIRES.format("alpha"))
        write(folder / "scaffold.sh", "exit 1\n")
        self.assert_refused("scaffold.sh")
        (folder / "scaffold.sh").unlink()
        self.add_case("bad", extra='plugins: ["../../..", "../../../.deps/other"]\n')
        self.assert_refused("another plugin")
        self.add_case("bad", extra="mocks: yes\n")
        self.assert_refused("unsupported keys")

    def test_cases_with_the_same_name_get_their_path(self):
        for suite in ("one", "two"):
            write(self.plugin / "evals" / suite / "same" / "case.yaml", "tags: [x]\n")
        self.assertLessEqual({"one/same", "two/same", "alpha-fires"}, set(codex_eval.find_cases(self.plugin)))
        self.assert_refused("no case with the name same", "--case", "same")

    def test_one_unsupported_case_of_a_tag_stops_the_whole_tag(self):
        self.add_case("bad", grader="type: llm")
        self.assert_refused("no model call was made", "--tag", "triggers")

    def test_bad_json_case(self):
        for data, text in (({"prompt": "x"}, "required or a forbidden"),
                           ({"prompt": "x", "required": ["("]}, "bad pattern"),
                           ({"prompt": "x", "required": ["a"], "scaffold": "rm"}, "unknown keys")):
            write(self.plugin / "evals" / "codex" / "bad.json", json.dumps(data))
            self.assert_refused(text)

    def test_out_inside_the_plugin(self):
        self.assert_refused("outside the plugin", "--case", "alpha-fires", "--out", str(self.plugin / "r.json"))

    def test_link_in_a_skill(self):
        link = self.plugin / "skills" / "alpha" / "link.md"
        try:
            link.symlink_to(self.plugin / "skills" / "beta" / "SKILL.md")
        except OSError:
            self.skipTest("this account cannot make a symlink")
        self.assert_refused("links are not allowed", "--case", "alpha-fires")


class CommandTests(CodexEvalCase):
    def test_command_is_isolated_and_read_only(self):
        command = codex_eval.build_command("codex", "gpt-x", ['C:/h/a "b"/SKILL.md'])
        for flag in ("--json", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check"):
            self.assertIn(flag, command)
        self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
        self.assertIn('skills.config=[{path="C:/h/a \\"b\\"/SKILL.md",enabled=false}]', command)
        self.assertEqual(command[-3:], ["-m", "gpt-x", "-"])
        self.assertFalse([part for part in command if "dangerously" in part])

    def test_work_folder_has_only_the_plugin_skills_and_is_removed(self):
        seen = {}

        def fake(command, prompt, cwd, timeout):
            seen["cwd"] = Path(cwd)
            seen["skills"] = sorted(path.parent.name for path in Path(cwd).rglob("SKILL.md"))
            return 0, stream(command_event("\n".join(ALPHA))), ""

        with mock.patch.object(codex_eval, "run_codex", fake):
            skills = codex_eval.plugin_skills(self.plugin)
            case = {"prompt": "p", "skills": []}
            codex_eval.run_case(case, skills, codex_eval.skill_markers(skills), ["codex"], 5)
        self.assertEqual(seen["skills"], ["alpha", "beta"])
        self.assertFalse(seen["cwd"].exists())

    def test_dry_run_and_list_start_nothing(self):
        for args in (("--case", "alpha-fires", "--dry-run"), ("--list",)):
            result, text, fake = self.run_main(*args)
            self.assertEqual(result, 0, text)
            self.assertIn("alpha-fires", text)
            fake.assert_not_called()


class OutputFormTests(CodexEvalCase):
    def test_line_numbers_preserve_bullets_and_table_markers(self):
        items = ["- do this task", "| first | second |", "- another rule"]
        event = command_event("\n".join(f"{n}\t{line}" for n, line in enumerate(items, 1)))
        self.assertEqual(codex_eval.skills_read([event["item"]], {"demo": set(items)}), ["demo"])

    def test_empty_file_search_and_git_status_do_not_imply_a_blocked_skill_read(self):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        for cmd, code in [("rg --files", 1), ("git status", 128), ("git log --format=%s", 128),
                          ("git diff HEAD~1", 129), ('pwsh -Command "git status"', 1),
                          ("rg --files -g '!node_modules'", 1), ("rg -n 'a(b)' .", 1)]:
            event = command_event("fatal: not a git repository" if "git " in cmd else "", command=cmd)
            event["item"].update(exit_code=code, status="failed")
            result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(event)])
            self.assertEqual(result, 0, text)

    def test_numbered_and_prefixed_reads_count(self):
        forms = {"nl and cat -n": "{n:6}\t{line}", "grep -n": "{n}:{line}", "grep -n context": "{n}-{line}",
                 "rg -n with a file": ".agents\\skills\\alpha\\SKILL.md:{n}:{line}",
                 "absolute path": "C:\\w x\\alpha\\SKILL.md:{n}:{line}", "Select-String": "> SKILL.md:{n}:{line}",
                 "PowerShell marker": "{n:3} | {line}", "PowerShell colon": "L{n}: {line}"}
        for form, pattern in forms.items():
            with self.subTest(form=form):
                output = "\n".join(pattern.format(n=n, line=line) for n, line in enumerate(ALPHA, 1))
                self.assertEqual(self.run_main("--case", "alpha-fires", outputs=[stream(command_event(output))])[0], 0)

    def test_direct_reads_keep_common_options(self):
        path = ".agents/skills/alpha/SKILL.md"
        for cmd in (f"Get-Content -Path {path}", f"Get-Content -LiteralPath {path} -Raw",
                    f"Get-Content {path} -TotalCount 200", f'Get-Content -LiteralPath "{path}" -Encoding UTF8',
                    f"cat -- {path}", f"head -200 {path}", f"head -n200 {path}", f"tail -n200 {path}",
                    f"cat {path} | head -n 200", f"cat {path} | head -n200", f"cat {path} | tail -n200",
                    f"cat < {path}", f"cat {path} 2>/dev/null",
                    f"Get-Content {path} | Select-Object -First 200"):
            with self.subTest(cmd=cmd):
                event = command_event("\n".join(ALPHA), cmd)
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(event)])
                self.assertEqual(code, 0, text)

    def test_an_explicit_path_cannot_credit_another_skill(self):
        for cmd in ("cat .agents/skills/beta/SKILL.md", "Get-Content -Raw .agents/skills/beta/SKILL.md",
                    "cat .agents/skills/alpha/references/SKILL.md"):
            with self.subTest(cmd=cmd):
                item = command_event("\n".join(ALPHA), cmd)["item"]
                self.assertEqual(codex_eval.skills_read([item], {"alpha": set(ALPHA)}), [])

    def test_a_split_quote_from_a_different_skill_cannot_supply_a_read(self):
        for folder in ("alpha", "beta"):
            calls = [command_event("> " + line, f"sed -n {n}p .agents/skills/{folder}/SKILL.md")["item"]
                     for n, line in enumerate(ALPHA, 4)]
            expected = ["alpha"] if folder == "alpha" else []
            self.assertEqual(codex_eval.skills_read(calls, {"alpha": set(ALPHA)}), expected)

    def test_an_escaped_bash_dot_cannot_hide_a_read(self):
        path = r".agents/skills/beta/SKILL\.md"
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for command, output, reason in (("cat", "\n".join(BETA), "expected no read of beta"),
                                        ("head -n 2", "---\nname: beta", "INCONCLUSIVE")):
            with self.subTest(command=command):
                beta = command_event(output, f"bash -lc '{command} {path}'")
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, beta)])
                self.assertEqual(result, 1, text)
                self.assertIn(reason, text)

    def test_an_ambiguous_suffix_cannot_prove_absence(self):
        path = r".agents/skills/beta/SKILL\.md"
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for cmd, output in (("cat -- " + path, "\n".join(BETA)),
                            ("head -2 " + path, "---\nname: beta"),
                            (f'bash -lc "sed -n \'1,2p\' {path}"', "---"),
                            ("cat " + path, ""),
                            ("head -n1 " + path, "---"),
                            ("head -n1 " + path + "< /dev/null", "---"),
                            (r"cat SKILL\.md", "---"),
                            ("head -1  " + path, "---"),
                            (r"Get-Content .agents\skills\beta\SKILL.md", "---")):
            with self.subTest(cmd=cmd):
                other = command_event(output, cmd)
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, other)])
                self.assertEqual(code, 1, text)
                self.assertIn("INCONCLUSIVE", text)

    def test_redirected_output_and_mixed_sources_are_not_direct_reads(self):
        for cmd in ("cat .agents/skills/alpha/SKILL.md >/dev/null",
                    "cat .agents/skills/alpha/SKILL.md 2>/dev/null; cat notes.md"):
            event = command_event("\n".join(ALPHA), cmd)["item"]
            self.assertEqual(codex_eval.skills_read([event], {"alpha": set(ALPHA)}), [])

    def test_a_folder_can_differ_from_its_skill_name(self):
        item = command_event("\n".join(ALPHA), 'cat ".agents/skills/folder/SKILL.md"')["item"]
        folders = {"alpha": Path("folder")}
        self.assertEqual(codex_eval.skills_read([item], {"alpha": set(ALPHA)}, folders), ["alpha"])

    def test_options_inside_quotes_stay_in_the_path(self):
        text = 'Get-Content ".agents/skills/alpha -Raw/SKILL.md"'
        self.assertEqual(codex_eval.read_path(text).parent.name, "alpha -Raw")

    def test_a_note_cannot_supply_a_read_or_cast_doubt_on_another_skill(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for cmd in ("cat notes.md", "head -n200 notes.md", "tail -n200 notes.md",
                    'pwsh -Command "Get-Content -Raw -LiteralPath notes.md"'):
            with self.subTest(cmd=cmd):
                quote = command_event("\n".join(ALPHA), cmd)
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(quote)])
                self.assertEqual(result, 1, text)
                self.assertIn("expected a read of alpha", text)
                neighbor = command_event("name: beta\n" + "\n".join(BETA), cmd)
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, neighbor)])
                self.assertEqual(result, 0, text)

    def test_distinct_lines_from_parts_of_one_skill_count_together(self):
        path = ".agents/skills/alpha/SKILL.md"
        for first, last in (
                (f"sed -n 5,6p {path}", f"sed -n 7,7p {path}"),
                (f"Get-Content -Path {path} | Select-Object -Skip 4 -First 2",
                 f"Get-Content -LiteralPath {path} | Select-Object -Skip 6 -First 1")):
            with self.subTest(first=first):
                parts = [command_event("\n".join(ALPHA[:2]), first), command_event(ALPHA[2], last)]
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(*parts)])
                self.assertEqual(result, 0, text)

    def test_partial_reads_need_distinct_lines_from_the_same_file(self):
        path = ".agents/skills/beta/SKILL.md"
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        part = command_event("\n".join(BETA[:2]), f"sed -n 5,6p {path}")
        for last in (part, command_event(BETA[2], "cat notes.md"),
                     command_event(BETA[2], "cat other/beta/SKILL.md"),
                     command_event(BETA[2], f"cat {path}", code=1),
                     command_event(BETA[2] + "\n[truncated]", f"cat {path}")):
            with self.subTest(last=last):
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, part, last)])
                self.assertEqual(result, 1, text)
                self.assertIn("INCONCLUSIVE", text)

    def test_complete_skill_in_a_command_with_other_checks(self):
        path = ".agents/skills/alpha/SKILL.md"
        source = (self.plugin / "skills/alpha/SKILL.md").read_text(encoding="utf-8")
        missing = "cat: AGENTS.md: No such file or directory\n"
        for text, output in (
                (f"cat {path}; ls -a", source + ".git\n"),
                (f'cd "$HOME" && pwd; cd /work; ls -a; cat AGENTS.md {path}; find .',
                 "/home/tester\n.agents\n" + missing + source)):
            event = command_event(output, f"bash -lc '{text}'")
            code, result, _ = self.run_main("--case", "alpha-fires", outputs=[stream(event)])
            self.assertEqual(code, 0, result)

    def test_cat_before_a_quoted_glob_in_the_displayed_command(self):
        path = ".agents/skills/alpha/SKILL.md"
        source = (self.plugin / "skills/alpha/SKILL.md").read_text(encoding="utf-8")
        text = f"""/bin/bash -lc 'ls -a; cat {path}; find . -name '"'*notes*' -print" """
        event = command_event(".git\n" + source, text)
        code, result, _ = self.run_main("--case", "alpha-fires", outputs=[stream(event)])
        self.assertEqual(code, 0, result)

    def test_compound_read_needs_the_path_and_the_whole_file(self):
        skills = codex_eval.plugin_skills(self.plugin)
        markers = codex_eval.skill_markers(skills)
        path = ".agents/skills/alpha/SKILL.md"
        source = (self.plugin / "skills/alpha/SKILL.md").read_text(encoding="utf-8")
        for text, output in (
                (f"cat {path}; ls", "\n".join(ALPHA)),
                (f"cat {path}; ls", source.replace("name: alpha", "name: beta")),
                (f"echo 'cat {path}; ls'; cat notes.md", source),
                (f"cat {path} >out; cat notes.md", source),
                (f"cat notes.md {path}; ls", source),
                (f"cat AGENTS.md {path}; ls", source),
                (f"cat {path}; ls", f"cat: {path}: Permission denied\n" + source),
                ("cat .agents/skills/beta/SKILL.md; ls", source)):
            with self.subTest(text=text):
                event = command_event(output, text)
                self.assertEqual(codex_eval.skills_read([event["item"]], markers, skills), [])
                code, result, _ = self.run_main("--case", "alpha-fires", outputs=[stream(event)])
                self.assertEqual(code, 1, result)

    def test_a_mention_in_a_compound_command_cannot_confirm_a_read(self):
        quote = command_event("SKILL.md\n" + "\n".join(BETA), "echo 'SKILL.md'; cat notes.md")
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(quote)])
        self.assertEqual(result, 1, text)
        self.assertIn("INCONCLUSIVE", text)

    def test_numbered_file_reads_count_in_both_shells(self):
        path = ".agents/skills/alpha/SKILL.md"
        for cmd, separator in (
                (f"nl -ba {path}", "\t"),
                ("$n=0; Get-Content -LiteralPath " + path + " | ForEach-Object { $n+=1; '{0} | {1}' -f $n,$_ }", " | ")):
            with self.subTest(cmd=cmd):
                output = "\n".join(f"{n}{separator}{line}" for n, line in enumerate(ALPHA, 1))
                result, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(command_event(output, cmd))])
                self.assertEqual(result, 0, text)

    def test_possible_reads_do_not_pass_as_not_started(self):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        for command, output, exit_code in (
                ("head -n 3 .agents/skills/beta/SKILL.md", "---\nname: beta", 0),
                ("Get-Content .agents/skills/beta/SKILL.md -TotalCount 2", "---", 0),
                ("rg version .", f"3:{BETA[1]}", 0),
                ("cat .agents/skills/*/SKILL.md", "---", 0),
                ("cd x; head -n 1 SKILL.md", "---", 0),
                ("rg beta .agents/skills", "", 1),
                ("Get-ChildItem -Recurse | Get-Content", "denied", 1),
                ("whoami", "denied", 1)):
            with self.subTest(command=command):
                event = command_event(output, command=command)
                event["item"]["exit_code"] = exit_code
                result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(event)])
                self.assertEqual(result, 1, text)

    def test_file_lists_and_reads_of_another_skill_pass_as_not_started(self):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        events = [command_event(".agents/skills/beta/SKILL.md", command="rg --files -g SKILL.md"),
                  command_event("\n".join(ALPHA), command="Get-Content .agents/skills/alpha/SKILL.md")]
        result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(*events)])
        self.assertEqual(result, 0, text)

    def test_escaped_dots_in_a_filter_or_backup_name_are_not_skill_reads(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for cmd, value in ((r"rg --files --hidden .agents | rg 'SKILL\.md$'", ".agents/skills/beta/SKILL.md"),
                           (r"cat .agents/skills/beta/SKILL\.md.bak", "backup")):
            with self.subTest(cmd=cmd):
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, command_event(value, cmd))])
                self.assertEqual(code, 0, text)

    def test_only_the_target_of_a_failed_read_stays_unknown(self):
        skills = codex_eval.plugin_skills(self.plugin)
        markers = codex_eval.skill_markers(skills)
        success = command_event("ok", "echo ok")["item"]
        for cmd in ("bash -lc 'rg title .agents/skills/alpha/SKILL.md'",
                    "cat /tmp/eval-1/.agents/skills/alpha/SKILL.md",
                    r"Get-Content C:\eval\.agents\skills\alpha\SKILL.md",
                    r'pwsh -Command "Get-Content -Raw .\.agents\skills\alpha\SKILL.md"',
                    r'pwsh -NoProfile -Command "Get-Content -LiteralPath .\\.agents\\skills\\alpha\\SKILL.md"',
                    "zsh -lc \"sed -n '1,220p' .agents/skills/alpha/SKILL.md\"",
                    'cat ".agents/skills/alpha/SKILL.md"'):
            with self.subTest(cmd=cmd):
                command = command_event("Access denied", cmd, code=2)["item"]
                self.assertEqual(codex_eval.unknown_reads([success, command], skills, markers), {"alpha"})

    def test_a_denied_escaped_path_does_not_hide_an_unrelated_read(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for skill, expected in (("alpha", 0), ("beta", 1)):
            with self.subTest(skill=skill):
                fail = command_event("Access denied", rf"cat .agents/skills/{skill}/SKILL\.md", code=1)
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, fail)])
                self.assertEqual(code, expected, text)
                if expected:
                    self.assertIn("INCONCLUSIVE", text)

    def test_an_escaped_search_term_is_not_the_name_of_a_file(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        search = r"rg 'SKILL\.md' .agents/skills/beta/references/guide.md"
        for cmd in (search, f'bash -lc "{search}"', search.replace("rg ", "grep -n ")):
            with self.subTest(cmd=cmd):
                event = command_event("Step 3 of SKILL.md points here.", cmd)
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, event)])
                self.assertEqual(code, 0, text)

    def test_an_escaped_file_after_the_search_term_can_hide_a_read(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for search, output in ((r"grep -m1 '^---$' SKILL\.md", "---"),
                               (r"rg -n title SKILL\.md", "2:title: guide"),
                               (r"rg 'SKILL\.md' SKILL\.md", "See SKILL.md here."),
                               (r"grep -f SKILL\.md notes.md", "---")):
            for cmd in (search, f'bash -lc "{search}"'):
                with self.subTest(cmd=cmd):
                    event = command_event(output, cmd)
                    code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, event)])
                    self.assertEqual(code, 1, text)
                    self.assertIn("INCONCLUSIVE", text)

    def test_search_options_stop_at_the_explicit_pattern(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        guide = ".agents/skills/beta/references/guide.md"
        for cmd, output, status in (
                ("grep -e -n SKILL.md | head -1", "Use grep -n here.", 1),
                (r"rg -l 'SKILL\.md' " + guide, guide, 0),
                (r"grep -in -e 'SKILL\.md' " + guide, "1:See SKILL.md", 0),
                (r"grep -n -e -i SKILL\.md | head -1", "3:Use grep -i here.", 1)):
            with self.subTest(cmd=cmd):
                event = command_event(output, cmd)
                code, text, _ = self.run_main("--case", "alpha-fires", outputs=[stream(good, event)])
                self.assertEqual(code, status, text)
                if status:
                    self.assertIn("INCONCLUSIVE", text)

    def test_denial_of_every_command_does_not_prove_a_negative(self):
        self.add_case("beta-quiet", quiet=NOT_FIRED.format("beta"))
        for cmd in ("ls -la", "rg --files -g SKILL.md", "pwsh -Command 'Get-ChildItem'",
                    "cat .agents/skills/alpha/SKILL.md", r"cat .agents/skills/alpha/SKILL\.md",
                    "rg text README.md", "git status"):
            with self.subTest(cmd=cmd):
                event = command_event("Access denied", cmd, code=1)
                result, text, _ = self.run_main("--case", "beta-quiet", outputs=[stream(event)])
                self.assertEqual(result, 1, text)
                self.assertIn("INCONCLUSIVE", text)

    def test_an_unclear_read_still_blocks_a_negative_result_after_a_known_read(self):
        good = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")
        for cmd, output, code in (
                ("rg title .agents/skills", "", 1),
                ("rg title .agents/skills/beta/SKILL.md", "", 1),
                ("rg --files; cat .agents/skills/beta/SKILL.md", "", 1),
                ("rg --files $(cat .agents/skills/beta/SKILL.md)", "", 1),
                ("cat .agents/skills/alpha/SKILL.md .agents/skills/beta/SKILL.md", "", 1),
                ("rg --files -f .agents/skills/beta/SKILL.md", "", 1),
                ("find . -name SKILL.md -exec cat {} +", "", 0),
                ("Get-ChildItem -Recurse | Get-Content", "denied", 1),
                ("cat .agents/skills/*/SKILL.md", "truncated", 1),
                ("cat .agents/skills/beta/SKILL.md", "", 0),
                ("cat .agents/skills/beta/SKILL.md", BETA[0] + "\n[truncated]", 0),
                ("rg title .agents/skills", "100 tokens truncated", 0),
                ("rg title .agents/skills", "12 chars truncated", 0),
                ("rg title .agents/skills", "[truncated]", 0),
                ("head -n 3 .agents/skills/beta/SKILL.md", "", 0),
                ("cat .agents/skills/missing/SKILL.md", "No such file", 1),
                ("rg title .agents/skills", "630 bytes omitted", 0),
                ("rg --files", BETA[0], 1)):
            with self.subTest(cmd=cmd):
                result, text, _ = self.run_main("--case", "alpha-fires",
                                                outputs=[stream(good, command_event(output, cmd, code))])
                self.assertEqual(result, 1, text)
                self.assertIn("INCONCLUSIVE", text)


class SafetyTests(CodexEvalCase):
    def test_each_feature_and_source_of_context_is_disabled(self):
        command = codex_eval.build_command("codex")
        disabled = [command[i + 1] for i, part in enumerate(command) if part == "--disable"]
        self.assertEqual(disabled, list(codex_eval.DISABLED_FEATURES))
        for setting in ('approval_policy="never"', "project_doc_max_bytes=0", "skills.bundled.enabled=false",
                        'web_search="disabled"'):
            self.assertIn(setting, command)

    def test_home_skills_are_found(self):
        user, home = self.tmp / "user", self.tmp / "codex-home"
        one = write(user / ".agents" / "skills" / "one" / "SKILL.md", "x")
        two = write(home / "skills" / "deep" / "two" / "SKILL.md", "x")
        with mock.patch.object(codex_eval.Path, "home", return_value=user), \
                mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            found = codex_eval.home_skill_files()
        self.assertLessEqual({one.as_posix(), two.as_posix()}, set(found))

    def test_environment_keeps_no_secrets(self):
        keep = {"PATH": "p", "CODEX_HOME": "c", "HTTPS_PROXY": "x", "SSL_CERT_FILE": "s", "LC_ALL": "C"}
        drop = dict.fromkeys(("OPENAI_API_KEY", "GITHUB_TOKEN", "AWS_SECRET_ACCESS_KEY", "OPENAI_BASE_URL"), "secret")
        with mock.patch.dict(os.environ, {**keep, **drop}, clear=True):
            env = codex_eval.child_env()
        self.assertEqual({key.upper(): value for key, value in env.items()}, keep)

    def test_timeout_fails_the_run(self):
        skills = codex_eval.plugin_skills(self.plugin)
        with mock.patch.object(codex_eval, "run_codex", side_effect=TimeoutError("codex did not finish")):
            result = codex_eval.run_case({"prompt": "p", "skills": []}, skills, {}, ["codex"], 1)
        self.assertFalse(result["passed"])
        self.assertIn("did not finish", result["failures"][0])

    def test_out_replaces_only_an_old_report(self):
        other = write(self.tmp / "source.py", "keep me")
        for out in (other, self.tmp, self.tmp / "none" / "r.json"):
            result, text, fake = self.run_main("--case", "alpha-fires", "--out", str(out))
            self.assertEqual(result, 2, text)
            fake.assert_not_called()
        self.assertEqual(other.read_text(encoding="utf-8"), "keep me")
        report = self.tmp / "report.json"
        for _ in range(2):
            result, text, _ = self.run_main("--case", "alpha-fires", "--out", str(report),
                                            outputs=[stream(command_event("\n".join(ALPHA)))])
            self.assertEqual(result, 0, text)
        self.assertEqual(list(self.tmp.glob("*.tmp")), [])

    def test_strict_isolation_stops_on_global_instructions(self):
        home = self.tmp / "codex-home"
        write(home / "AGENTS.md", "Be brief.")
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            result, text, fake = self.run_main("--case", "alpha-fires", "--strict-isolation")
            self.assertEqual(result, 2, text)
            fake.assert_not_called()
            result, text, _ = self.run_main("--case", "alpha-fires", "--dry-run")
            self.assertEqual(result, 0, text)
            self.assertIn("warning", text)

    def test_a_trigger_case_warns_that_codex_hides_the_description(self):
        home = self.tmp / "empty-home"
        home.mkdir()
        answer = self.tmp / "answer.json"
        write(answer, json.dumps({"prompt": "Do it.", "required": ["done"]}))
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            for case, warned in (("alpha-fires", True), (str(answer), False)):
                with self.subTest(case=case):
                    result, text, _ = self.run_main("--case", case, "--dry-run")
                    self.assertEqual(result, 0, text)
                    self.assertEqual("`when_to_use`" in text, warned, text)

    def test_missing_inputs_and_reparse_point(self):
        for args in (("--case", "none"), ("--case", str(self.tmp / "none.json"))):
            self.assertEqual(self.run_main(*args)[0], 2)
        with mock.patch.object(codex_eval, "is_link", return_value=True), \
                self.assertRaisesRegex(codex_eval.Unsupported, "links are not allowed"):
            codex_eval.plugin_skills(self.plugin)


class RepositoryCaseTests(unittest.TestCase):
    """The real cases of the repository that the runner says it supports."""

    def test_example_and_a_real_trigger_case_load(self):
        plugin = REPO / "essentials" / "dev-essentials"
        skills = codex_eval.plugin_skills(plugin)
        cases = codex_eval.select_cases(plugin, skills, codex_eval.skill_markers(skills),
                                        ["compose-pr-fires", str(REPO / "tests/evals/codex/final-answer.json")], None)
        self.assertEqual([case["kind"] for case in cases], ["trigger", "json"])

    def test_compose_pr_fires_after_an_unrelated_search_failure(self):
        plugin = REPO / "essentials" / "dev-essentials"
        skills = codex_eval.plugin_skills(plugin)
        markers = codex_eval.skill_markers(skills)
        case, = codex_eval.select_cases(plugin, skills, markers, ["compose-pr-fires"], None)
        reads = [command_event((skills[name] / "SKILL.md").read_text(encoding="utf-8"),
                               f"cat .agents/skills/{name}/SKILL.md") for name in ("compose-pr", "write-markdown")]
        for cmd in ("/usr/bin/bash -lc 'rg --files -g SKILL.md .agents/skills'",
                    "find . -maxdepth 2 -name SKILL.md",
                    'C:/Program Files/Git/bin/bash.exe -lc "rg --files -g SKILL.md missing"',
                    r'"C:\Program Files\PowerShell\7\pwsh.exe" -Command "rg --files -g SKILL.md"',
                    r'pwsh -Command "Get-ChildItem -Recurse -Filter SKILL.md"',
                    "rg missing .agents/skills/compose-pr/SKILL.md"):
            with self.subTest(cmd=cmd):
                output = stream(*reads, command_event("", cmd, code=0 if cmd.startswith("find ") else 1),
                                command_event("", 'pwsh -Command "Get-ChildItem -Filter SKILL.md -Recurse missing"'))
                with mock.patch.object(codex_eval, "run_codex", return_value=(0, output, "")):
                    result = codex_eval.run_case(case, skills, markers, ["codex"], 5)
                self.assertEqual(result["skills_read"], ["compose-pr", "write-markdown"])
                self.assertEqual(result["verdict"], "pass", result["failures"])

    def test_a_denied_directory_list_cannot_read_a_second_skill(self):
        skills = {"alpha": Path("alpha"), "beta": Path("beta")}
        markers = {"alpha": set(ALPHA), "beta": set(BETA)}
        success = command_event("\n".join(ALPHA), "cat .agents/skills/alpha/SKILL.md")["item"]
        for cmd in ("ls .agents/skills", "rg --files .agents/skills", "Get-ChildItem -Recurse .agents"):
            with self.subTest(command=cmd):
                denied = command_event("Permission denied", cmd, code=2)["item"]
                self.assertEqual(codex_eval.unknown_reads([success, denied], skills, markers), {"alpha"})

    def test_a_failed_search_of_another_file_marks_no_skill_unknown(self):
        item = command_event("README.md: No such file", "rg title README.md", code=2)["item"]
        success = command_event("ok", "echo ok")["item"]
        skills = {"alpha": Path("alpha")}
        self.assertEqual(codex_eval.unknown_reads([success, item], skills, {"alpha": set(ALPHA)}), set())


if __name__ == "__main__":
    unittest.main()
