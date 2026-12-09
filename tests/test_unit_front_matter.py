"""
Parse the frontmatter of every skill, command, and agent of each plugin with PyYAML, a real YAML parser.
claude plugin validate --strict can pass a frontmatter that is not valid YAML (issue #435). Claude Code then loads
the unit with no description. CI installs the PyYAML version that .github/workflows/tests.yml names.
"""
import unittest

from support import REPO
from test_claude_ai_sync import ENTITY_GLOBS, plugin_roots
from test_eval_front_matter import parse_yaml, require_yaml
from testkit import ScratchCase

# The keys that a frontmatter must hold as a string that is not empty, for each glob of ENTITY_GLOBS.
REQUIRED_KEYS = {"skills/*/SKILL.md": ("name", "description"), "agents/*.md": ("name", "description"),
                 "commands/*.md": ("description",)}


def unit_files(plugin_root):
    """
    (glob, path) for each SKILL.md, command, and agent file of one plugin, with the globs of the claude.ai sync test.
    """
    return [(pattern, path) for pattern in ENTITY_GLOBS for path in sorted(plugin_root.glob(pattern))]


def unit_problems(plugin_root, base=REPO):
    """
    One 'path: reason' line for each unit file whose frontmatter does not parse, or lacks a required string key.
    The path is relative to base.
    """
    problems = []
    for pattern, path in unit_files(plugin_root):
        data, reason = parse_yaml(path)
        if data is not None:
            missing = [key for key in REQUIRED_KEYS[pattern]
                       if not isinstance(data.get(key), str) or not data[key].strip()]
            reason = f"no string value for {', '.join(missing)}" if missing else None
        if reason:
            problems.append(f"{path.relative_to(base).as_posix()}: {reason}")
    return problems


class UnitScanTests(ScratchCase):
    """
    The scan on a plugin folder in a temporary folder.
    """

    def setUp(self):
        super().setUp()
        require_yaml(self)

    def write(self, relative, front_matter):
        path = self.tmp / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\n{front_matter}\n---\n\nThe body.\n", encoding="utf-8")

    def scan(self):
        return unit_problems(self.tmp, self.tmp)

    def test_a_good_skill_command_and_agent_pass(self):
        self.write("skills/one/SKILL.md", "name: one\ndescription: >\n  Two lines\n  of text: with a colon.")
        self.write("commands/two.md", 'description: "Wait for the push: post no reply."')
        self.write("agents/three.md", "name: three\ndescription: Find code.\ntools: [Read, Grep]")
        self.assertEqual(self.scan(), [])

    def test_the_colon_example_of_write_markdown_fails_in_each_kind_of_unit(self):
        bad = "description: Safe by default: skips inactive items."
        self.write("skills/one/SKILL.md", f"name: one\n{bad}")
        self.write("commands/two.md", bad)
        self.write("agents/three.md", f"name: three\n{bad}")
        self.assertEqual(self.scan(), [
            "skills/one/SKILL.md: line 3: mapping values are not allowed here",
            "agents/three.md: line 3: mapping values are not allowed here",
            "commands/two.md: line 2: mapping values are not allowed here",
        ])

    def test_the_flow_sequence_example_of_write_markdown_fails(self):
        self.write("commands/two.md",
                   "description: Two.\nargument-hint: [<folder> ...] [exclude=<substring>[,<substring>...]]")
        problems = self.scan()
        self.assertEqual(len(problems), 1)
        self.assertRegex(problems[0], r"^commands/two\.md: line 3: ")

    def test_a_skill_or_an_agent_with_no_name_fails(self):
        self.write("skills/one/SKILL.md", "description: One.")
        self.write("agents/three.md", "description: Find code.")
        self.write("commands/two.md", "description: Two.")
        self.assertEqual(self.scan(), ["skills/one/SKILL.md: no string value for name",
                                       "agents/three.md: no string value for name"])

    def test_a_description_that_is_not_a_string_or_is_empty_fails(self):
        self.write("commands/date.md", "description: 2026-12-09")
        self.write("commands/empty.md", "description:")
        self.write("commands/blank.md", 'description: "  "')
        self.write("agents/list.md", "name: list\ndescription: [a, b]")
        self.assertEqual(self.scan(), [
            "agents/list.md: no string value for description",
            "commands/blank.md: no string value for description",
            "commands/date.md: no string value for description",
            "commands/empty.md: no string value for description",
        ])

    def test_a_unit_with_no_front_matter_fails(self):
        path = self.tmp / "commands" / "plain.md"
        path.parent.mkdir(parents=True)
        path.write_text("# Plain\n\nNo frontmatter.\n", encoding="utf-8")
        self.assertEqual(self.scan(), ["commands/plain.md: the file does not start with a frontmatter line '---'"])


class RepositoryUnitFrontMatterTest(unittest.TestCase):
    """
    The scan on the units of every plugin.
    """

    def setUp(self):
        require_yaml(self)

    def test_the_globs_find_each_kind_of_unit(self):
        self.assertEqual(set(REQUIRED_KEYS), set(ENTITY_GLOBS),
                         "Give each glob of ENTITY_GLOBS its keys in REQUIRED_KEYS.")
        found = {pattern: [path for root in plugin_roots() for path in root.glob(pattern)] for pattern in ENTITY_GLOBS}
        self.assertEqual([pattern for pattern, paths in found.items() if not paths], [],
                         "No unit file matches these globs. A wrong glob makes the scan pass with no file.")

    def test_every_unit_front_matter_parses_and_has_its_keys(self):
        problems = [problem for root in plugin_roots() for problem in unit_problems(root)]
        self.assertEqual(problems, [], "Fix the frontmatter of these units. Quote a value that holds a colon "
                                       "and a space, or that starts with [ or another YAML indicator. "
                                       "See the skill write-markdown.")


if __name__ == "__main__":
    unittest.main()
