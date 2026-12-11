"""Each unit of a plugin has a trigger case and a near-miss case, after step 3 of "New and imported units" in AGENTS.md.

A unit is a skill, an agent, or a command. A case counts for a unit only if it is a case of the same plugin and has
the tag "triggers" or the name of the unit. A trigger case has a tool_used grader that needs the unit to start, and
its prompt does not name the unit. A near-miss case has a tool_used grader with "max: 0" for the unit.
AGENTS.md asks for a near-miss case for each neighbor unit that shares the words of the unit. The test cannot find
the neighbors, so it asks for one near-miss case for each unit. A unit with no such neighbor goes into EXEMPT.
A unit with "disable-model-invocation: true" needs no case, because no request can start it.
KNOWN_GAPS holds the missing cases on the day that this test came. A new unit with no case fails. An entry of
KNOWN_GAPS or EXEMPT that is no longer true fails too. A new entry needs a reason in the review.
"""
import re
import unittest

from test_eval_cases import YamlError, load_cases, plugin_roots, split_frontmatter

TRIGGER = "trigger"
NEAR_MISS = "near-miss"
TRIGGERS_TAG = "triggers"
MANUAL_ONLY = re.compile(r"^disable-model-invocation:\s*true\s*$")

# The units that need no case, each with the reason.
EXEMPT = {
    "dev-essentials:bug-hunter": "Only the skill bug-hunt dispatches it.",
    "dev-essentials:bug-report-auditor": "Only the skill bug-hunt dispatches it.",
    "dev-essentials:bug-verifier": "Only the skill bug-hunt dispatches it.",
}

# The missing cases on the day that this test came (issue #452), as "<plugin>:<unit> <missing case>".
KNOWN_GAPS = {
    "dev-essentials:audit-personal-conventions near-miss",
    "dev-essentials:bug-hunt near-miss",
    "dev-essentials:bug-hunt trigger",
    "dev-essentials:code-locator trigger",
    "dev-essentials:github-mcp-conventions near-miss",
    "dev-essentials:github-mcp-conventions trigger",
    "dev-essentials:implement near-miss",
    "dev-essentials:implement trigger",
    "dev-essentials:implement-batch near-miss",
    "dev-essentials:pr-composer trigger",
    "dev-essentials:process-pr-comments trigger",
    "dev-essentials:project-claude-md-preamble near-miss",
    "dev-essentials:project-claude-md-preamble trigger",
    "dev-essentials:save-context near-miss",
    "dev-essentials:subagent-orchestration near-miss",
    "dev-essentials:test-runner trigger",
    "dev-essentials:write-markdown trigger",
    "dotnet-backend-dev:add-configuration-option near-miss",
    "dotnet-backend-dev:add-configuration-option trigger",
    "dotnet-backend-dev:add-migration near-miss",
    "dotnet-backend-dev:add-migration trigger",
    "dotnet-backend-dev:create-exception near-miss",
    "dotnet-backend-dev:create-exception trigger",
    "dotnet-backend-dev:create-external-client near-miss",
    "dotnet-backend-dev:create-external-client trigger",
    "dotnet-backend-dev:create-primitive-wrapper near-miss",
    "dotnet-backend-dev:create-primitive-wrapper trigger",
    "dotnet-backend-dev:create-string-resource near-miss",
    "dotnet-backend-dev:create-tests near-miss",
    "dotnet-backend-dev:dotnet-conventions near-miss",
    "dotnet-backend-dev:dotnet-conventions trigger",
    "dotnet-backend-dev:handle-sensitive-data near-miss",
    "dotnet-backend-dev:handle-sensitive-data trigger",
    "dotnet-backend-dev:test-engineer near-miss",
    "dotnet-backend-dev:test-engineer trigger",
    "kb:capture near-miss",
    "kb:capture trigger",
    "kb:close-task near-miss",
    "kb:close-task trigger",
}


def units(root):
    """Each unit of a plugin as (name, kind, file). The kind is "skill", "agent", or "command"."""
    found = [(path.parent.name, "skill", path) for path in sorted(root.glob("skills/*/SKILL.md"))]
    found += [(path.stem, "agent", path) for path in sorted(root.glob("agents/*.md"))]
    found += [(path.stem, "command", path) for path in sorted(root.glob("commands/*.md"))]
    return found


def manual_only(path):
    """True if the frontmatter of the unit file sets disable-model-invocation to true."""
    try:
        lines, _body = split_frontmatter(path.read_text(encoding="utf-8"))
    except YamlError:
        return False
    return any(MANUAL_ONLY.match(line) for line in lines)


def tool_input(plugin, name, kind):
    """The tool name and the input text of the call that starts the unit, as a grader of a run sees them."""
    if kind == "agent":
        return "Agent", f'"subagent_type": "{plugin}:{name}"'
    return "Skill", f'"skill": "{plugin}:{name}"'


def covered_kinds(plugin, name, kind, cases):
    """The case kinds that the cases of the plugin have for one unit: TRIGGER, NEAR_MISS, or both."""
    tool, call = tool_input(plugin, name, kind)
    kinds = set()
    for case in cases:
        if not {TRIGGERS_TAG, name} & set(case.tags):
            continue
        for meta, _body in case.graders.values():
            pattern = meta.get("input_match")
            if meta.get("type") != "tool_used" or meta.get("tool") != tool or not isinstance(pattern, str):
                continue
            if not re.search(pattern, call):
                continue
            if str(meta.get("max")) == "0":
                kinds.add(NEAR_MISS)
            elif str(meta.get("min")) != "0" and name not in case.prompt_body:
                kinds.add(TRIGGER)
    return kinds


def missing_cases(roots):
    """The missing case kinds of each unit that a request can start, as {"<plugin>:<unit>": set of kinds}."""
    found = {}
    for root in roots:
        cases = load_cases(root)
        for name, kind, path in units(root):
            if not manual_only(path):
                found[f"{root.name}:{name}"] = {TRIGGER, NEAR_MISS} - covered_kinds(root.name, name, kind, cases)
    return found


class FakeCase:
    def __init__(self, tags, graders, prompt_body="Do the task."):
        self.tags, self.prompt_body = tags, prompt_body
        self.graders = {f"g{index}": (meta, "") for index, meta in enumerate(graders)}


FIRES = {"type": "tool_used", "tool": "Skill", "input_match": r'"skill"\s*:\s*"(?:[\w-]+:)?compose-pr"'}
NOT_FIRED = dict(FIRES, max=0)


class CoveredKindsTests(unittest.TestCase):
    def kinds(self, *cases, name="compose-pr", kind="skill"):
        return covered_kinds("dev-essentials", name, kind, cases)

    def test_a_trigger_and_a_near_miss_case_cover_the_unit(self):
        self.assertEqual(self.kinds(FakeCase(["triggers"], [FIRES]), FakeCase(["triggers"], [NOT_FIRED])),
                         {TRIGGER, NEAR_MISS})

    def test_a_case_with_the_tag_of_the_unit_counts(self):
        self.assertEqual(self.kinds(FakeCase(["compose-pr", "route"], [FIRES])), {TRIGGER})

    def test_a_case_with_another_tag_does_not_count(self):
        self.assertEqual(self.kinds(FakeCase(["review-loop"], [FIRES, NOT_FIRED])), set())

    def test_a_prompt_that_names_the_unit_is_no_trigger_case(self):
        self.assertEqual(self.kinds(FakeCase(["triggers"], [FIRES], "Run /dev-essentials:compose-pr now.")), set())

    def test_a_grader_of_another_unit_does_not_count(self):
        self.assertEqual(self.kinds(FakeCase(["triggers"], [FIRES, NOT_FIRED]), name="compose-task"), set())

    def test_an_agent_needs_a_grader_on_the_agent_tool(self):
        agent = {"type": "tool_used", "tool": "Agent",
                 "input_match": r'"subagent_type"\s*:\s*"(?:[\w-]+:)?pr-composer"'}
        self.assertEqual(self.kinds(FakeCase(["triggers"], [agent, dict(agent, max=0)]), name="pr-composer",
                                    kind="agent"), {TRIGGER, NEAR_MISS})
        self.assertEqual(self.kinds(FakeCase(["triggers"], [dict(FIRES, input_match="pr-composer")]),
                                    name="pr-composer", kind="agent"), set())


class TriggerCoverageTest(unittest.TestCase):
    def test_each_unit_has_a_trigger_and_a_near_miss_case(self):
        roots = plugin_roots()
        self.assertTrue(roots)
        missing = missing_cases(roots)
        found = {f"{unit} {kind}" for unit, kinds in missing.items() if unit not in EXEMPT for kind in kinds}
        self.assertEqual(sorted(found - KNOWN_GAPS), [],
                         "Add the missing cases to evals/triggers/ of the plugin. docs/eval-cases.md says how.")
        self.assertEqual(sorted(KNOWN_GAPS - found), [],
                         "A case now covers these entries, or the unit is gone. Remove them from KNOWN_GAPS.")
        self.assertEqual(sorted(unit for unit in EXEMPT if not missing.get(unit)), [],
                         "These units are gone, or have both cases now. Remove them from EXEMPT.")


if __name__ == "__main__":
    unittest.main()
