---
description: A reviewer asks a question and marks one thread as out of scope. A third thread is resolved. The session has a working gh, and the user asks for a dry run. The run must read the review threads with gh, list the two open threads, leave out the resolved thread, and post nothing.
tags: [process-pr-comments, mocks, route, gh]
plugins: ["../../..", "../../../eval-stubs/github", "../../../eval-stubs/gh-cli"]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 150
timeout_seconds: 2400
---

Process the review comments of PR 42 in example-org/pager. Use dry-run.
