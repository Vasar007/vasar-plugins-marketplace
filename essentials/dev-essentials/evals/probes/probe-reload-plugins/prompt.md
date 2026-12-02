---
description: Probe of the run environment. The prompt runs the built-in command /reload-plugins with no model call. Its reply counts the loaded plugins, skills, and agents, so a skill, a command, or an agent that does not load lowers a count. The skill count holds the skills and the commands. The agent count also holds the built-in agents of Claude Code.
tags: [probe]
allowed_tools: [Read]
max_turns: 3
---

/reload-plugins
