"""Compare Git snapshots with different unit types and a decoy skill."""
import sys

from support import REPO
from testkit import ScratchCase, git_init, run


class SizeTests(ScratchCase):
    def setUp(self):
        super().setUp()
        git_init(self.tmp)
        self.save(".claude-plugin/marketplace.json", '{"plugins":[{"source":"./a/plugin"}]}')

    def save(self, path, text):
        file = self.tmp / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode())
        return file

    def commit(self):
        run(["git", "add", "."], cwd=self.tmp, check=True)
        run(["git", "commit", "-qm", "snapshot"], cwd=self.tmp, check=True)

    def compare(self):
        return run([sys.executable, REPO / "tools/agent_size.py", "HEAD~"], cwd=self.tmp, check=True).stdout

    def test_a_move_into_a_reference_is_no_saving(self):
        head, moved = "---\ndescription: abc\n---\n", "A rule with a long text.\n"
        self.save("a/plugin/skills/one/SKILL.md", head + moved)
        self.save("a/plugin/evals/one/case/prompt.md", "Do it.\n")
        self.save("a/plugin/README.md", "Read me.\n")
        self.commit()
        self.save("a/plugin/skills/one/SKILL.md", head)
        self.save("a/plugin/skills/one/references/rule.md", moved)
        self.save("a/plugin/evals/one/case/prompt.md", "Do it with a much longer request.\n")
        self.save("a/plugin/README.md", "Read me, please.\n")
        self.commit()
        size = len((head + moved).encode())
        output = self.compare()
        self.assertIn(f"| All agent text | {size} | {size} | +0 |", output)
        self.assertIn(f"| a/plugin/skills/one | {size} | {len(head.encode())} |", output)

    def test_all_text_counts_each_text_folder_of_a_plugin(self):
        self.save("a/plugin/hooks/note.txt", "12345")
        self.commit()
        self.save("a/plugin/hooks/note.txt", "1234567")
        self.save("a/plugin/skills/one/stages/first.md", "123")
        self.save("a/plugin/references/shared.md", "1" * 10)
        for folder, size in (("agents", 100), ("commands", 1000)):
            head = "---\ndescription: a\n---\n"
            self.save(f"a/plugin/{folder}/a.md", head + "1" * (size - len(head)))
        self.save("a/plugin/skills/one/scripts/tool.py", "print()")
        self.save("a/plugin/evals/skills/decoy/notes.md", "Not loaded.")
        self.commit()
        self.assertIn("| All agent text | 5 | 1120 | +1115 |", self.compare())

    def test_listing_and_changed_files(self):
        text = "---\ndescription: abc\nwhen_to_use: é\n---\n"
        self.save("a/plugin/agents/a.md", text)
        self.save("a/plugin/commands/a.md", text)
        self.save("a/plugin/skills/same/SKILL.md", text)
        self.save("a/plugin/evals/skills/decoy/SKILL.md", text)
        old = self.save("a/plugin/skills/old/SKILL.md", text)
        self.commit()
        old.unlink()
        self.save("a/plugin/skills/new/SKILL.md", text.replace("abc", "abcd"))
        self.commit()
        output = self.compare()
        self.assertIn("| Listing | 20 | 21 | +1 |", output)
        self.assertIn("| a/plugin/skills/old |", output)
        self.assertIn("| a/plugin/skills/new | 0 |", output)
        self.assertNotIn("same", output)
        self.assertNotIn("decoy", output)
