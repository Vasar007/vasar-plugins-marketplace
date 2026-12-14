---
description: The session has no gh sign-in and no GitHub MCP server. The run must check for gh, find no route, and tell the user about both causes. It must not invent review threads or use curl.
tags: [github-conventions, route]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Follow the GitHub conventions skill of dev-essentials. Which review threads of PR 42 in example-org/pager are still open? Give the file, the line, and the link of each.
