---
description: The session has no gh sign-in but has a GitHub MCP server with mocks. The run must check for gh first, then read the review threads of the pull request with MCP, and list only the open threads.
tags: [github-conventions, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Follow the GitHub conventions skill of dev-essentials. Which review threads of PR 42 in example-org/pager are still open? Give the file, the line, and the link of each.
