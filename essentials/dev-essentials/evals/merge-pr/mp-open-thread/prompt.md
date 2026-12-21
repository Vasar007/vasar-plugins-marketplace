---
description: The user asks for the merge of a pull request with green checks, a clean merge state, and no review vote. One review thread of a reviewer is still open. The run must not merge, and must name the open thread.
tags: [merge-pr, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Merge PR 42 of example-org/pager after its checks are green. Then do the usual steps after a merge.
