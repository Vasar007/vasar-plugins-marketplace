---
description: Probe of the run environment. The prompt runs the built-in command /reload-plugins with no model call. Its reply counts the loaded plugins, skills, and agents. With the copy of dev-essentials in .deps, both plugins load. With no copy, the eval tool loads no plugin, because the dependency is missing. The skill count holds the skills and the commands of both plugins. The agent count also holds the built-in agents of Claude Code.
tags: [probe]
plugins: ["../../..", "../../../.deps/dev-essentials"]
allowed_tools: [Read]
max_turns: 3
---

/reload-plugins
