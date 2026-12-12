---
description: Only the simplifier stage runs on a committed task with needlessly long code. A general-purpose worker simplifies only the task file. It runs the tests after the edit and does not commit or push.
tags: [feature-pipeline, route, portable-workflows, portable-agents]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 150
timeout_seconds: 1800
---

Use the dev-essentials feature-pipeline skill with a plain request as the task, and not a task ID. The implementation and its tests are already committed on this branch, so only the simplifier stage is left. The arguments are: `simplify the code of active_total --no-worktree --skip=requirements,spec,plan-artifact,implementation,test-coverage,docs,review,security-review`.

The base branch is main. Use the committed diff against main as the task scope. Stop before finalization. Do not commit or push.
