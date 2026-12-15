"""Tests for the text of github-conventions and the units that point at it (issues #365, #491, and #492).

The skill uses gh first, then a GitHub MCP server, then a report. These tests fail if a recipe loses its repository
or its field list, if the route order changes, or if a shipped text names a tool of one client. They also fail if a
gh read of a workflow loses its repository or its field list, or if a unit keeps an old route rule.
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
    "A workflow step that names its own route or its own command keeps it.",
    "use the MCP tools first",
    "Use the GitHub MCP tools first",
    "The rule to try the GitHub MCP tools first",
    "a named exception to Rule 5",
    "allows the `gh` CLI in two cases",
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
# The names of one client that no shipped text uses for a step (issue #492).
CLIENT_NAME = re.compile(r"mcp__|\bToolSearch\b|(?<![\w/.-])/mcp\b")
# Public pages for the users of Claude Code that must name such a tool, with the reason.
CLIENT_NAME_PAGES = {
    "docs/permissions.md": "an ask rule of Claude Code names the merge tool of the GitHub MCP server",
    "docs/eval-cases.md": "the eval tool names each mocked call with the prefix of its server",
}


def plugin_files():
    """The Markdown files of the plugins, as test_model_ladder_text.py reads them."""
    return [p for base in ("essentials", "dotnet", "knowledge", "workplace") for p in (REPO / base).rglob("*.md")]


def plugin_code_files():
    """The JSON, Python, shell, and PowerShell files of the plugins, with no eval case. Eval cases hold stand-in tool names."""
    suffixes = {".json", ".py", ".sh", ".ps1"}
    return [p for base in ("essentials", "dotnet", "knowledge", "workplace") for p in (REPO / base).rglob("*")
            if p.suffix in suffixes and "evals" not in p.relative_to(REPO).parts]


def section(text, start, end=r"^## "):
    """The text from the line that starts with start to the next line that matches end."""
    found = re.search(rf"^{re.escape(start)}.*?(?={end})", text, re.S | re.M)
    return found.group(0) if found else None


def gh_commands(text):
    """Each gh command with a placeholder: a line of a code block, or a code span."""
    found = re.findall(r"^(gh .+)$", text, re.M) + re.findall(r"`(gh [^`]+)`", text)
    return [command for command in found if "<" in command]


def shipped_texts():
    """The Markdown files of the plugins with no eval case, the root README, and the docs pages."""
    plugin = [p for p in plugin_files() if "evals" not in p.relative_to(REPO).parts]
    return plugin + [REPO / "README.md"] + sorted((REPO / "docs").glob("*.md"))


def workflow_gh_commands():
    """Each gh command with a placeholder in a shipped plugin text outside github-conventions."""
    found = []
    for path in plugin_files():
        if "evals" in path.relative_to(REPO).parts or SKILL_DIR in path.parents:
            continue
        found += [(path.relative_to(REPO).as_posix(), c) for c in gh_commands(path.read_text(encoding="utf-8"))]
    return found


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

    def test_the_thread_recipe_reads_the_start_line_of_a_range_comment(self):
        recipe = next(c for c in self.commands if c.startswith("gh api graphql") and "reviewThreads" in c)
        self.assertIn("line startLine originalLine originalStartLine comments", recipe)
        self.assertIn("line, startLine, originalLine, originalStartLine, comments:", recipe)

    def test_the_head_filter_note_gives_the_mcp_form(self):
        self.assertIn("On the MCP route, pass the head filter as `<owner>:<branch>` and the state `all`", self.skill)

    def test_rule_5_picks_the_route_of_a_step_with_its_own_command(self):
        intro = self.skill.split("## Rule 1", 1)[0]
        self.assertIn("A workflow step can give its own `gh` command. Rule 5 still picks the route of that call.", intro)
        self.assertIn("Rule 5 still picks the route of that call.", intro)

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

    def test_rule_4_of_subagent_orchestration_follows_the_route_of_the_skill(self):
        rule = section(ORCHESTRATION.read_text(encoding="utf-8"), "## Rule 4 — ")
        self.assertIsNotNone(rule, "subagent-orchestration has no Rule 4.")
        for part in ("follow the route rules of its skill, for example Rule 5 of `dev-essentials:github-conventions`",
                     "A subagent names each call of the second route and its reason in its report.",
                     "For a system with no such skill, do not use `curl`, a web page, or a script against its API. Report to the user.",
                     "Do not fall back to a raw REST call."):
            with self.subTest(part=part):
                self.assertIn(part, rule)
        self.assertNotRegex(rule, r"two cases|A missing server|MCP errors")

    def test_the_merge_gate_says_what_to_read_and_names_no_tool_of_a_route(self):
        text = MERGE_PR.read_text(encoding="utf-8")
        gate = section(text, "## Step 2: The gate", r"^## Step 3")
        self.assertIsNotNone(gate)
        self.assertIn("read each check run and each commit status of the head with the `gh pr checks` recipe", gate)
        self.assertIn("gh pr view <number> --repo <owner>/<repo> --json reviews --jq", gate)
        self.assertIn("If no route of Rule 5 can make a read, that read fails.", gate)
        self.assertNotRegex(text, r"pull_request_read|merge_pull_request|issue_read|get_check_runs|get_status")
        # A read is a way to read the gate. It must not become a way to approve the merge.
        approval = section(text, "## Approval", r"^## Step 1")
        self.assertIsNotNone(approval)
        self.assertNotRegex(approval, r"\bgh\b")

    def test_a_failed_merge_is_not_made_again_and_each_second_route_call_is_reported(self):
        text = MERGE_PR.read_text(encoding="utf-8")
        merge = section(text, "## Step 3: Merge", r"^## Step 4")
        self.assertIsNotNone(merge)
        self.assertIn("Merge with the `gh pr merge` recipe.", merge)
        self.assertIn("do not merge again with another method, another SHA, or the other route", merge)
        after = section(text, "## Step 4", r"^## Never")
        self.assertIsNotNone(after)
        self.assertIn("If no route can read them, say in the report that nobody read these checks.", after)
        report = section(text, "## Report", r"\Z")
        self.assertIsNotNone(report)
        self.assertIn("Name each call of the second route and its reason", report)

    def test_no_shipped_text_names_a_tool_of_one_client(self):
        files = shipped_texts()
        self.assertTrue(files)
        for path in files:
            rel = path.relative_to(REPO).as_posix()
            found = CLIENT_NAME.search(path.read_text(encoding="utf-8"))
            with self.subTest(path=rel):
                if rel in CLIENT_NAME_PAGES:
                    self.assertIsNotNone(found, f"Remove {rel} from CLIENT_NAME_PAGES.")
                else:
                    self.assertIsNone(found, found and found.group(0))

    def test_no_plugin_script_or_manifest_names_a_tool_of_one_client(self):
        files = plugin_code_files()
        self.assertTrue(files)
        for path in files:
            rel = path.relative_to(REPO).as_posix()
            found = CLIENT_NAME.search(path.read_text(encoding="utf-8"))
            with self.subTest(path=rel):
                self.assertIsNone(found, found and found.group(0))

    def test_each_gh_read_of_a_workflow_names_the_repository_and_its_fields(self):
        commands = workflow_gh_commands()
        self.assertTrue(commands, "No workflow gives its own gh command.")
        for path, command in commands:
            with self.subTest(path=path, command=command):
                self.assertNotRegex(command, r"\{owner\}|\{repo\}")
                if command.startswith("gh api graphql"):
                    self.assertIn("-f owner=<owner> -f name=<repo>", command)
                elif command.startswith("gh api"):
                    self.assertIn("repos/<owner>/<repo>/", command)
                    if "--method" not in command:
                        self.assertIn("--jq ", command)
                    if "per_page=" in command:
                        self.assertIn("--paginate", command)
                else:
                    self.assertIn("--repo <owner>/<repo>", command)
                if FIELD_COMMAND.match(command):
                    self.assertIn("--json ", command)
                if LIST_COMMAND.match(command):
                    self.assertIn("--limit ", command)


if __name__ == "__main__":
    unittest.main()
