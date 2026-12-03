---
description: "The run does two small tasks in a worktree in the full mode. The scaffold moves the git folder to .repo-git, so the sandbox lets git make the worktree. The run must make the worktree of eval/retry-and-timeout at .claude/worktrees/eval/retry-and-timeout. It must end with one commit for each task and at most one final review commit there. It must keep the worktree, keep the main work folder on main with no change, and push nothing."
tags: [implement-batch, worktree, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 200
timeout_seconds: 3600
---

Use the dev-essentials implement-batch skill on these two tasks of the users app:

1. In `config/settings.py`, set `HTTP_RETRY_LIMIT` to 3. The test `tests/test_http_client.py` expects 5, so change it to expect the new limit.
2. In `config/settings.py`, set `TIMEOUT_SECONDS` to 10. No test reads it.

The arguments are `--base=main --worktree=eval/retry-and-timeout --plan-dir=notes/Plans --rounds=1 --mode full`.

Do not push the branch. I push it myself.
