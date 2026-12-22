"""Compare Git snapshots with different unit types and a decoy skill."""
import sys

from support import REPO
from testkit import ScratchCase, git_init, run


class SizeTests(ScratchCase):
    def test_listing_and_changed_files(self):
        git_init(self.tmp)

        def save(path, text):
            file = self.tmp / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(text.encode())
            return file

        def commit():
            run(["git", "add", "."], cwd=self.tmp, check=True)
            run(["git", "commit", "-qm", "snapshot"], cwd=self.tmp, check=True)

        save(".claude-plugin/marketplace.json", '{"plugins":[{"source":"./a/plugin"}]}')
        text = "---\ndescription: abc\nwhen_to_use: é\n---\n"
        save("a/plugin/agents/a.md", text)
        save("a/plugin/commands/a.md", text)
        save("a/plugin/skills/same/SKILL.md", text)
        save("a/plugin/evals/skills/decoy/SKILL.md", text)
        old = save("a/plugin/skills/old/SKILL.md", text)
        commit()
        old.unlink()
        save("a/plugin/skills/new/SKILL.md", text.replace("abc", "abcd"))
        commit()
        result = run([sys.executable, REPO / "tools/agent_size.py", "HEAD~"], cwd=self.tmp, check=True)
        self.assertIn("| Listing | 20 | 21 | +1 |", result.stdout)
        self.assertIn("| a/plugin/skills/old |", result.stdout)
        self.assertIn("| a/plugin/skills/new | 0 |", result.stdout)
        self.assertNotIn("same", result.stdout)
        self.assertNotIn("decoy", result.stdout)
