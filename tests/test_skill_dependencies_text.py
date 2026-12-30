"""Text tests for the dependencies and the central rules of the dev-essentials workflows.

A later edit must not make a workflow need an outside plugin again, copy a central rule into a second
place, or let the read-only rules of the three bug hunt agents drift apart.
"""
import re
import unittest

from support import REPO

PLUGIN = REPO / "essentials/dev-essentials"
OUTSIDE = re.compile(r"code-simplifier|feature-dev|claude-md-management|claude-md-improver|pr-review-toolkit")
GIT_SYNC = "skills/git-sync/SKILL.md"
STAGING_LINK = "Rule 4 of `dev-essentials:git-sync`"
STAGING_UNITS = (
    "commands/implement-task.md",
    "commands/implement.md",
    "skills/feature-pipeline/references/stage-launch.md",
    "skills/implement-batch/SKILL.md",
    "skills/process-pr-comments/SKILL.md",
    "skills/research-implement-review-report/SKILL.md",
    "skills/review-loop/SKILL.md",
)
# A ban on a force push or on a skipped hook, in words.
HISTORY_BAN = re.compile(
    r"(?i)\b(?:never|do not|no)\b[^.]*?(?:force[- ]push|force the push|`--no-verify`|skip a hook)"
)
# A direct removal skips the search of the worktree skill for changes and nested repositories.
DIRECT_REMOVAL = re.compile(r"(?i)\bworktree\s+(?:remove|prune)\b")
WORKTREE_SKILL = "skills/git-worktree-management/"
AGENTS = ("bug-hunter", "bug-report-auditor", "bug-verifier")


def unit_texts():
    """Each Markdown text that the plugin ships, without its evals."""
    paths = [PLUGIN / "CODEX.md"]
    for folder in ("agents", "commands", "references", "skills"):
        paths += sorted((PLUGIN / folder).rglob("*.md"))
    return {path.relative_to(PLUGIN).as_posix(): path.read_text(encoding="utf-8") for path in paths}


class WorktreeRemovalTests(unittest.TestCase):
    def test_local_cleanup_switches_only_the_merged_branch(self):
        text = (PLUGIN / "skills/merge-pr/SKILL.md").read_text(encoding="utf-8")
        cleanup = text.split("3. Merged local branch:", 1)[1].split("\n4.", 1)[0]
        self.assertIn("If the main checkout holds the PR branch, switch it to the base.", cleanup)
        self.assertIn("If a linked worktree holds it, remove the worktree with Workflow C", cleanup)

    def test_only_the_worktree_skill_names_the_git_removal(self):
        for name, text in unit_texts().items():
            if not name.startswith(WORKTREE_SKILL):
                with self.subTest(file=name):
                    self.assertNotRegex(text, DIRECT_REMOVAL)

    def test_the_workflows_that_remove_a_worktree_name_its_skill(self):
        texts = unit_texts()
        for name in ("skills/merge-pr/SKILL.md", "skills/feature-pipeline/references/cleanup.md"):
            with self.subTest(file=name):
                self.assertRegex(texts[name], r"(?i)remove (?:that|the) worktree with Workflow C of `dev-essentials:git-worktree-management`")


class OutsidePluginTests(unittest.TestCase):
    def test_no_shipped_text_names_an_outside_plugin(self):
        for name, text in unit_texts().items():
            with self.subTest(file=name):
                self.assertNotRegex(text, OUTSIDE)

    def test_each_pipeline_stage_starts_a_built_in_or_own_agent(self):
        skill = unit_texts()["skills/feature-pipeline/SKILL.md"]
        agents = re.findall(r"(?m)^\| \w+ \| `[\w-]+` \| (.+?) \|", skill)
        self.assertGreater(len(agents), 8)
        for agent in agents:
            with self.subTest(agent=agent):
                self.assertRegex(agent, r"^(?:`general-purpose`|`dev-essentials:[\w-]+`|none\b.*)$")

    def test_stage_5_states_its_own_criteria(self):
        stage = unit_texts()["skills/feature-pipeline/stages/simplifier.md"]
        criteria = stage.split("## Criteria", 1)[1].split("\n## ", 1)[0]
        for reason in ("Logic repeats", "Code has no caller", "A layer adds no value"):
            self.assertIn(reason, criteria)

    def test_dual_review_has_two_lenses_and_one_merged_list(self):
        texts = unit_texts()
        briefs = texts["skills/review-loop/references/reviewer-briefs.md"]
        self.assertIn("- Reviewer A: correctness, security, and edge cases.", briefs)
        self.assertIn("- Reviewer B: requirements, repository conventions, tests, and simplicity.", briefs)
        skill = texts["skills/review-loop/SKILL.md"]
        self.assertIn("two independent `general-purpose` reviewers on the same diff", skill)
        self.assertIn("merge the findings that name the same defect into one finding", skill)

    def test_review_loop_offers_no_custom_agent_parameter(self):
        params = unit_texts()["skills/review-loop/SKILL.md"]
        self.assertNotIn("| `--fixer <", params)
        self.assertNotIn("<plugin>:<agent>", params)

    def test_the_audit_of_optimize_skill_ships_its_criteria(self):
        report_format = unit_texts()["skills/optimize-skill/references/audit-report-format.md"]
        self.assertIn("## Text quality criteria", report_format)


class CentralRuleTests(unittest.TestCase):
    def test_only_git_sync_spells_out_the_blanket_add(self):
        texts = unit_texts()
        self.assertIn("Never run `git add -A` or `git add .`.", texts[GIT_SYNC])
        for name, text in texts.items():
            if name != GIT_SYNC:
                with self.subTest(file=name):
                    self.assertNotRegex(text, r"git add (?:-A|--all|\.(?=`))")

    def test_each_unit_that_stages_points_at_rule_4(self):
        texts = unit_texts()
        for name in STAGING_UNITS:
            with self.subTest(file=name):
                self.assertIn(STAGING_LINK, texts[name])

    def test_each_history_ban_outside_work_modes_points_at_its_home(self):
        found = 0
        for name, text in unit_texts().items():
            if name.startswith("skills/work-modes/"):
                continue
            for line in text.splitlines():
                if HISTORY_BAN.search(line):
                    found += 1
                    with self.subTest(file=name, line=line[:80]):
                        self.assertIn("`dev-essentials:work-modes`", line)
        self.assertGreater(found, 5)

    def test_the_narrower_push_exceptions_stay(self):
        texts = unit_texts()
        skill = texts["skills/process-pr-comments/SKILL.md"]
        self.assertIn("Never push to a protected branch, or to any branch other than the PR source branch.", skill)
        self.assertRegex(skill, r"Only `deep-fix` can squash or reset its own unpushed commits\.")


def read_only_rules(agent):
    """The numbered read-only rules of one bug hunt agent, without their numbers."""
    text = unit_texts()[f"agents/{agent}.md"]
    part = text.split("## Read-only rules", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"(?m)^\d+\. (.+)$", part))


class BugHuntReadOnlyTests(unittest.TestCase):
    def test_the_three_agents_share_the_common_rules_word_for_word(self):
        hunter, auditor, verifier = (read_only_rules(agent) for agent in AGENTS)
        common = hunter & auditor & verifier
        starts = (
            "Read code only from the snapshots.",
            "Do not edit, build, test, or run anything in the live repository.",
            "In the report folder, change only",
            "Against the live repository, run only these git commands",
            "Never create, edit, close, label, or comment on GitHub",
            "Keep your progress file up to date",
            "Edit the report and other Markdown files",
        )
        for start in starts:
            with self.subTest(rule=start):
                self.assertTrue(any(rule.startswith(start) for rule in common))

    def test_the_hunter_and_the_verifier_share_all_their_rules(self):
        self.assertEqual(read_only_rules("bug-hunter"), read_only_rules("bug-verifier"))


class BaselineDecisionTests(unittest.TestCase):
    def test_stage_three_receives_the_decision_for_the_same_failure(self):
        pipeline = PLUGIN / "skills/feature-pipeline"
        launch = (pipeline / "references/stage-launch.md").read_text(encoding="utf-8")
        stage = (pipeline / "stages/implementation.md").read_text(encoding="utf-8")
        route = next(line for line in launch.splitlines() if line.startswith("- `<clarifications>`:"))
        self.assertIn("Stage 3", route)
        for item in ("failed test", "error", "answer"):
            self.assertIn(item, route)
        baseline = next(line for line in stage.splitlines() if "for a baseline" in line)
        self.assertIn("<clarifications>", baseline)
        self.assertIn("that test and error", baseline)
        self.assertIn("stop and report", baseline)
        self.assertIn("The full test command passes on the final state.", stage)


if __name__ == "__main__":
    unittest.main()
