"""Checks of the Codex packaging: the .agents/plugins catalog, the .codex-plugin manifests, and their hooks.

The docstring of each test names the bug that makes it fail.
"""
import json
import unittest

from support import REPO


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


CLAUDE = load(REPO / ".claude-plugin" / "marketplace.json")
ROOTS = {entry["name"]: REPO / entry["source"] for entry in CLAUDE["plugins"]}


class CodexMarketplaceTest(unittest.TestCase):
    def test_both_catalogs_list_the_same_plugins_at_the_same_paths(self):
        """Fails if a plugin is added, removed, or moved in one catalog only."""
        codex = load(REPO / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(codex["name"], CLAUDE["name"])
        self.assertEqual([(e["name"], e["source"]["source"], e["source"]["path"]) for e in codex["plugins"]],
                         [(e["name"], "local", e["source"]) for e in CLAUDE["plugins"]])
        for entry in codex["plugins"]:
            self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})

    def test_each_codex_manifest_has_the_name_and_version_of_the_claude_manifest(self):
        """Fails if a version bump changes one of the two manifests only."""
        for name, root in ROOTS.items():
            path = root / ".codex-plugin" / "plugin.json"
            if path.is_file():
                with self.subTest(name):
                    codex, claude = load(path), load(root / ".claude-plugin" / "plugin.json")
                    self.assertEqual((codex["name"], codex["version"]), (claude["name"], claude["version"]))
                    self.assertTrue((root / codex["skills"]).is_dir())

    def test_codex_runs_no_claude_hook(self):
        """Fails if a plugin with Claude hooks lets Codex load hooks/hooks.json by default."""
        with_hooks = [name for name, root in ROOTS.items() if (root / "hooks" / "hooks.json").is_file()]
        self.assertTrue(with_hooks)
        for name in with_hooks:
            with self.subTest(name):
                manifest = load(ROOTS[name] / ".codex-plugin" / "plugin.json")
                self.assertEqual(manifest["hooks"], "./hooks/codex-hooks.json")
                hooks = load(ROOTS[name] / manifest["hooks"])["hooks"]
                if name == "kb":
                    self.assertEqual(set(hooks), {"PreToolUse", "PostToolUse", "SessionEnd",
                                                  "SessionStart", "SubagentStart"})
                    for event, groups in hooks.items():
                        for group in groups:
                            for handler in group["hooks"]:
                                self.assertFalse(handler.get("async"))
                                self.assertEqual(handler["timeout"], 3 if event == "SessionEnd" else
                                                 120 if event.endswith("ToolUse") else 10)
                                for key in ("command", "commandWindows"):
                                    self.assertIn(" -I -B ", handler[key])
                                    self.assertIn("scripts/codex_hook.py", handler[key])
                else:
                    self.assertEqual(hooks, {})


if __name__ == "__main__":
    unittest.main()
