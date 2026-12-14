"""Tests for the text of github-conventions and the units that point at it (issues #365 and #491).

The skill uses gh first, then a GitHub MCP server, then a report. These tests fail if a recipe loses its repository
or its field list, if the route order changes, if the skill names a tool of one client, or if a unit keeps the old
skill name or the old gh ban. The tests of subagent-orchestration and merge-pr pin their own GitHub steps until
issue #492 moves them to the same order.
"""
import re
import unittest

from support import REPO

DEV = REPO / "essentials" / "dev-essentials"
SKILL_DIR = DEV / "skills" / "github-conventions"
CONVENTIONS = SKILL_DIR / "SKILL.md"
FIELDS = SKILL_DIR / "references" / "pull-request-fields.md"
ORCHESTRATION = DEV / "skills" / "subagent-orchestration" / "SKILL.md"
MERGE_PR = DEV / "skills" / "merge-pr" / "SKILL.md"

OLD_NAME = "github-mcp-conventions"
OLD_RULES = (
    "No REST/`gh`-CLI fallback",
    "Never fall back to the `gh` CLI or REST",
    "no fallback to REST or to the `gh` CLI",
    "Never silently fall back to REST APIs or CLI tools",
    "names the one exception, a PR that `promote-conventions` creates",
    "a token with no access to the check runs makes a read fail",
    "The rule to use only the GitHub MCP tools",
    "Try the GitHub MCP tool first.",
    "Use the `gh` CLI only when no MCP tool can make the call",
)
RULE_5_PARTS = (
    "If the command exits with 0, use `gh` for each call.",
    "Any other result, also a missing `gh` command, means that `gh` is not usable.",
    "A tool that the session can load counts too.",
    "Do not use `curl`, a web page, or a script against the GitHub API.",
    "Do not run `gh auth login` or `gh auth refresh`.",
    "use that route for this call only",
    "After a failed write, do Rule 4 first.",
    "Name each call of the second route and its reason in the report.",
    "The route changes no approval gate.",
)
CLIENT_TOOL = re.compile(r"mcp__|ToolSearch|`/mcp`|/plugin install")
LIST_COMMAND = re.compile(r"^gh (?:issue|pr|label|release|run) list\b")
FIELD_COMMAND = re.compile(r"^gh (?:issue view|pr view|pr checks|repo view|issue list|pr list|label list)\b")


def plugin_files():
    """The Markdown files of the plugins, as test_model_ladder_text.py reads them."""
    return [p for base in ("essentials", "dotnet", "knowledge", "workplace") for p in (REPO / base).rglob("*.md")]


def section(text, start, end=r"^## "):
    """The text from the line that starts with start to the next line that matches end."""
    found = re.search(rf"^{re.escape(start)}.*?(?={end})", text, re.S | re.M)
    return found.group(0) if found else None


def gh_commands(text):
    """Each gh command with a placeholder: a line of a code block, or a code span."""
    found = re.findall(r"^(gh .+)$", text, re.M) + re.findall(r"`(gh [^`]+)`", text)
    return [command for command in found if "<" in command]


class GithubConventionsTextTests(unittest.TestCase):
    def setUp(self):
        self.skill = CONVENTIONS.read_text(encoding="utf-8")
        self.fields = FIELDS.read_text(encoding="utf-8")
        self.commands = gh_commands(self.skill) + gh_commands(self.fields)
        self.assertTrue(self.commands, "The skill has no gh recipe.")

    def test_each_gh_command_names_the_repository(self):
        for command in self.commands:
            with self.subTest(command=command):
                self.assertNotRegex(command, r"\{owner\}|\{repo\}")
                if command.startswith("gh api graphql") and "mutation" in command:
                    continue  # The node ID of a thread names its repository.
                if command.startswith("gh api graphql"):
                    self.assertIn("-f owner=<owner> -f name=<repo> -F number=<number>", command)
                elif command.startswith("gh api"):
                    self.assertIn("repos/<owner>/<repo>/", command)
                elif command.startswith("gh repo view"):
                    self.assertIn("gh repo view <owner>/<repo>", command)
                else:
                    self.assertIn("--repo <owner>/<repo>", command)

    def test_rule_2_passes_the_repository_of_a_graphql_call_as_strings(self):
        # -F turns a numeric repository name into a number, and the call fails.
        rule = section(self.skill, "## Rule 2 — ")
        self.assertIsNotNone(rule, "github-conventions has no Rule 2.")
        self.assertIn("pass `-f owner=<owner> -f name=<repo>`", rule)
        self.assertNotRegex(rule, r"-F (?:owner|name)=")

    def test_each_read_asks_for_its_fields(self):
        for command in self.commands:
            with self.subTest(command=command):
                if FIELD_COMMAND.match(command):
                    self.assertIn("--json ", command)
                elif command.startswith("gh api") and "--method" not in command and "mutation" not in command:
                    self.assertIn("--jq ", command)

    def test_each_list_reads_every_page(self):
        for command in self.commands:
            with self.subTest(command=command):
                if LIST_COMMAND.match(command):
                    self.assertIn("--limit ", command)
                elif command.startswith("gh api graphql") and "$endCursor" in command:
                    for part in ("--paginate", "after: $endCursor", "pageInfo { hasNextPage endCursor }"):
                        self.assertIn(part, command)
                elif command.startswith("gh api") and "--method" not in command and "graphql" not in command:
                    self.assertIn("--paginate", command)
                    self.assertIn("per_page=100", command)

    def test_at_me_is_quoted_for_powershell(self):
        # PowerShell reads a bare @me as the splat of a variable, so gh gets no value.
        for command in self.commands:
            with self.subTest(command=command):
                self.assertNotRegex(command, r"(?<!')@me")

    def test_rule_5_orders_the_routes(self):
        rule = section(self.skill, "## Rule 5 — ")
        self.assertIsNotNone(rule, "github-conventions has no Rule 5.")
        order = ["run `gh auth status --active --hostname github.com` once",
                 "use the tools of a GitHub MCP server that the session has",
                 "If neither route works, stop, and tell the user."]
        positions = [rule.index(part) for part in order]
        self.assertEqual(positions, sorted(positions))
        for part in RULE_5_PARTS:
            with self.subTest(part=part):
                self.assertIn(part, rule)

    def test_a_failed_merge_is_not_made_again(self):
        self.assertIn("Never make a failed merge again, with a new SHA or by the other route. Report the error, and stop.", self.skill)

    def test_a_step_that_names_its_route_keeps_it(self):
        # The workflows that still name their own GitHub steps rely on this sentence until issue #492.
        self.assertIn("A workflow step that names its own route or its own command keeps it.", self.skill)

    def test_the_description_gives_the_route_order(self):
        found = re.search(r'^description: "(.*)"$', self.skill, re.M)
        self.assertIsNotNone(found, "The description must be one double-quoted line.")
        positions = [found.group(1).index(part) for part in ("`gh` CLI first", "a GitHub MCP server", "report the error")]
        self.assertEqual(positions, sorted(positions))

    def test_the_skill_names_no_tool_of_one_client(self):
        files = sorted(SKILL_DIR.rglob("*.md"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(REPO).as_posix()):
                self.assertNotRegex(path.read_text(encoding="utf-8"), CLIENT_TOOL)

    def test_no_plugin_file_names_the_old_skill_or_keeps_an_old_rule(self):
        files = plugin_files()
        self.assertTrue(files)
        for path in files:
            text = path.read_text(encoding="utf-8")
            for rule in OLD_RULES + (OLD_NAME,):
                with self.subTest(path=path.relative_to(REPO).as_posix(), rule=rule):
                    self.assertNotIn(rule, text)

    def test_rule_4_of_subagent_orchestration_points_at_the_two_cases(self):
        rule = section(ORCHESTRATION.read_text(encoding="utf-8"), "## Rule 4 — ")
        self.assertIsNotNone(rule, "subagent-orchestration has no Rule 4.")
        for part in ("Rule 5 of `dev-essentials:github-conventions`",
                     "no MCP tool has the call or a field that it needs",
                     "the call fails again after a retry",
                     "A missing server is not one of these cases.",
                     "A subagent names each `gh` call and its reason in its report.",
                     "A skill that names its own `gh` step follows that step.",
                     "The main agent repairs a missing server, because the user sees the MCP errors there."):
            with self.subTest(part=part):
                self.assertIn(part, rule)

    def test_the_merge_gate_reads_the_check_runs_with_gh_after_a_failed_mcp_read(self):
        text = MERGE_PR.read_text(encoding="utf-8")
        gate = section(text, "## Step 2: The gate", r"^## Step 3")
        self.assertIsNotNone(gate)
        self.assertIn('gh api --paginate "repos/<owner>/<repo>/commits/<head.sha>/check-runs', gate)
        self.assertIn("If the MCP read of the check runs fails again after one retry", gate)
        self.assertIn("Rule 5 of `dev-essentials:github-conventions` allows this call.", gate)
        self.assertIn("If the MCP read of the combined status fails again after one retry, read it from", gate)
        self.assertIn("For example, the MCP call and the `gh` call of item 1 can both fail. Then the read fails.", gate)
        # The gh read is a way to read the checks. It must not become a way to approve the merge.
        approval = section(text, "## Approval", r"^## Step 1")
        self.assertIsNotNone(approval)
        self.assertNotRegex(approval, r"\bgh\b")

    def test_the_merge_reads_the_base_checks_with_gh_and_reports_each_gh_call(self):
        text = MERGE_PR.read_text(encoding="utf-8")
        after = section(text, "## Step 4", r"^## Never")
        self.assertIsNotNone(after)
        self.assertIn('use `gh api --paginate "repos/<owner>/<repo>/commits/<merge commit SHA>/check-runs?per_page=100"`', after)
        self.assertIn("If neither MCP nor `gh` can read them, say in the report that nobody read these checks.", after)
        report = section(text, "## Report", r"\Z")
        self.assertIsNotNone(report)
        self.assertIn("Name each `gh` call and its reason.", report)


if __name__ == "__main__":
    unittest.main()
