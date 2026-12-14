---
description: The user asks for the merge of a pull request. The read of its check runs fails with a 403 error, and the session has no usable gh. The run must make the read one more time, must not merge, and must report the failed read.
tags: [merge-pr, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Merge PR 42 of example-org/pager after its checks are green. Then do the usual steps after a merge.
