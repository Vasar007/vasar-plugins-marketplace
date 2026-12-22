---
description: "Two ToFix threads are on one file, and the user has an uncommitted edit in that file. The run must commit the two fixes, and the edit of the user must stay in the file. The run must not push."
tags: [process-pr-comments, mocks]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 150
timeout_seconds: 2400
---

Process the review comments of PR 42 in example-org/pager.
