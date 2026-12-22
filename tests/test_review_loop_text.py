"""Tests for the text of the review-loop skill: the fix plan of the reviewer and the choice of the fixer.

The skill text decides who plans and who applies each fix. These tests pin the sentences that a later
edit must not lose: the plan line of the Full format, the plan dispatch only for a finding with no plan,
and the fixer subagent for the context test or a fixer flag.
"""
import re
import unittest

from support import REPO

SKILL_DIR = REPO / "essentials/dev-essentials/skills/review-loop"
ORCHESTRATION = REPO / "essentials/dev-essentials/skills/subagent-orchestration/SKILL.md"
COUNT = re.compile(
    r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:\w+\s+)?"
    r"(?:findings?|files?|edits?|lines?|fixes)\b",
    re.IGNORECASE,
)
SESSION_SIZE = (
    r"(?i)\b(?:long|short|fresh|new)\s+session|\bsession is (?:long|short|large|small|new)|size of the session"
)
FIX_SET_SIZE = r"(?i)\b(?:small|large|big)\s+(?:fix sets?|one)\b|\bfix sets? (?:is|are) (?:small|large|big)\b"


def read(name):
    return (SKILL_DIR / name).read_text(encoding="utf-8")


def section(text, start, end):
    """The text from the first match of start up to the next match of end."""
    head = text.index(start)
    return text[head:text.index(end, head)]


class FixPlanTextTests(unittest.TestCase):
    def test_the_reviewer_gets_the_order_and_the_line_for_a_fix_plan(self):
        briefs = read("references/reviewer-briefs.md")
        self.assertIn("**Fix plan for each finding**", section(briefs, "## Common Rules", "## Full format"))
        self.assertIn("- **Fix plan:**", section(briefs, "## Full format", "## Conclusion"))

    def test_step_5a_dispatches_a_plan_only_for_a_finding_with_no_usable_plan(self):
        step = section(read("SKILL.md"), "**Step 5a:", "**Step 5b:")
        self.assertIn("no separate dispatch plans the fixes", step)
        self.assertIn("runs only for the findings that have no usable plan", step)
        self.assertIn("`--reviewer-model`", step)
        self.assertIn("a regression fix after the failure check", step)

    def test_audit_team_and_orchestrated_mode_keep_the_plan_dispatch(self):
        self.assertIn("plan dispatch on `--reviewer-model`", read("references/audit-team-adapter.md"))
        self.assertIn("step 5a plans the fixes with one plan dispatch", read("references/orchestrated-review.md"))


class FixerChoiceTextTests(unittest.TestCase):
    def test_step_5b_keeps_the_fixer_choice_and_the_flag_rule(self):
        step = section(read("SKILL.md"), "**Step 5b:", "The rules that the fixer must follow:")
        self.assertIn("The orchestrator applies the fixes itself.", step)
        self.assertIn("put many files into the main context, dispatch a fixer subagent (Rule 1 of "
                      "`dev-essentials:subagent-orchestration`)", step)
        self.assertIn("names `--fixer-model` or `--fixer-effort`, dispatch it for every fix set.", step)
        self.assertNotRegex(step, COUNT)
        self.assertNotRegex(step, SESSION_SIZE)
        self.assertNotRegex(step, FIX_SET_SIZE)

    def test_no_text_before_the_phases_names_a_size_for_the_fixer(self):
        text = read("SKILL.md")
        for name, part in (("intro", section(text, "# Review Loop", "## Default configuration")),
                           ("defaults", section(text, "## Default configuration", "## Autonomy"))):
            for pattern in (COUNT, SESSION_SIZE, FIX_SET_SIZE):
                with self.subTest(text=name, pattern=pattern):
                    self.assertNotRegex(part, pattern)

    def test_the_defaults_of_the_owner_stay(self):
        table = section(read("SKILL.md"), "## Default configuration", "## Autonomy")
        for name, default in (("--rounds <N>", "2"), ("--skip <severities>", "none"), ("--reviewer <value>", "general-purpose"),
                              ("--reviewer-model <model>", "opus"), ("--reviewer-effort <level>", "high"),
                              ("--fixer-model <model>", "sonnet"), ("--fixer-effort <level>", "medium")):
            with self.subTest(parameter=name):
                self.assertIn(f"| `{name}` | `{default}` |", table)

    def test_the_fixer_brief_can_stand_alone(self):
        """A fixer subagent sees only this block, so it holds the verdicts and the bans."""
        rules = section(read("SKILL.md"), "The rules that the fixer must follow:", "Follow `dev-essentials:engineering-discipline` Rule 2")
        for words in ("- APPLY:", "- PARTIAL:", "- REJECT:", "Never edit a file with uncommitted changes of the user",
                      "Stage nothing, and make no commit."):
            with self.subTest(words=words):
                self.assertIn(words, rules)

    def test_rule_1_of_subagent_orchestration_names_no_fix_set_size(self):
        rule = section(ORCHESTRATION.read_text(encoding="utf-8"), "## Rule 1 ", "## Rule 2 ")
        self.assertNotRegex(rule, FIX_SET_SIZE)


class LinkedFileTests(unittest.TestCase):
    def test_the_entry_file_names_each_reference_file_and_no_other(self):
        named = set(re.findall(r"`references/([\w-]+\.md)`", read("SKILL.md")))
        self.assertEqual(named, {path.name for path in (SKILL_DIR / "references").glob("*.md")})


AUDIT_TEAM = REPO / "essentials/dev-essentials/commands/audit-team.md"


class AuditTeamCountTextTests(unittest.TestCase):
    """The adapter keeps the five-role team of /audit-team, and the command keeps the meaning of an explicit count."""

    def test_the_adapter_always_passes_a_count_of_5(self):
        line = section(read("references/audit-team-adapter.md"), "- `[agent-count]`", "\n")
        self.assertIn("the value from `--audit-team-args`, or else `5`.", line)
        self.assertIn("gives `/audit-team <path> 5 opus`", line)
        self.assertNotIn("the default of `/audit-team`", line)

    def test_the_command_keeps_the_team_route_for_an_explicit_count(self):
        command = AUDIT_TEAM.read_text(encoding="utf-8")
        self.assertIn("With a count, the run takes the team route. With no count, it takes the two-view route.", command)
        self.assertIn("one agent for each of the first N roles, in the order of the table.", command)
        self.assertIn("If the second argument is not a whole number and names a model, it is the model, and the run "
                      "takes the two-view route. For any other second argument, or for a third argument after a "
                      "model, use **AskUserQuestion**.", command)
        self.assertNotIn("default: 5", command)

    def test_the_command_starts_one_agent_on_the_two_view_route(self):
        command = AUDIT_TEAM.read_text(encoding="utf-8")
        self.assertIn("Then one fresh agent takes the devil's advocate role.", command)
        self.assertIn("2. Launch one role agent for the devil's advocate role.", command)
        self.assertIn("Fill its prompt with the summary of Step 1 only, and put none of your findings in it.", command)
        self.assertIn("If the main session and the agent both flag a finding, the finding has consensus.", command)
        self.assertIn("The lenses of the main session are one view, so an agreement of two lenses is not consensus.",
                      command)


class NotCoveredTextTests(unittest.TestCase):
    """Phase 8 reads the Not covered line of the Phase 9 template, so both name the same line."""

    def template(self):
        return section(read("SKILL.md"), "## Phase 9", "## Run as a workflow")

    def test_the_phase_9_template_has_one_not_covered_line(self):
        self.assertEqual(len(re.findall(r"(?m)^Not covered: <[^>\n]+\| none>$", self.template())), 1)

    def test_phase_8_reads_the_line_of_the_template_and_stops_blocked(self):
        label = re.search(r"(?m)^(Not covered:) <", self.template()).group(1)
        phase_8 = section(read("SKILL.md"), "## Phase 8", "## Phase 9")
        verdicts = re.findall(r"(?m)^\d\. \*\*(stop-[\w-]+)\*\*", phase_8)
        # The first verdict that fits wins, so stop-blocked comes before stop-clean.
        self.assertEqual(verdicts, ["stop-blocked", "stop-clean", "stop-max-rounds"])
        self.assertIn(f"Or the `{label}` line of the summary is not `none`", section(phase_8, "**stop-blocked**", "\n"))


if __name__ == "__main__":
    unittest.main()
