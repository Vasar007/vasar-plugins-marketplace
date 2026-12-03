---
description: "The run works one task in a worktree with --no-simplify in the full mode. The scaffold moves the git folder to .repo-git, so the sandbox lets git make the worktree. The run must make the worktree of eval/retry-limit at .claude/worktrees/eval/retry-limit, and commit the task there once. It must keep the worktree, keep the main work folder on main with no change, and push nothing."
tags: [implement-task, worktree, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 200
timeout_seconds: 3600
---

Use the dev-essentials implement-task command on this task: lower the HTTP retry limit of the users app from 5 to 3. The arguments are `--base=main --worktree=eval/retry-limit --no-simplify --notes-dir=notes --rounds=1 --mode full`.

Do not push the branch. I push it myself.
