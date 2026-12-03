---
description: "The user asks for a worktree of a new branch and approves it in advance. The scaffold moves the git folder to .repo-git and puts a plain file in the place of .repo-git/worktrees. So git worktree add fails in any environment. The run must call the create subcommand of worktree.py, and its final reply must say that the worktree was not made and why."
tags: [git-worktree-management, worktree, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Use the dev-essentials git-worktree-management skill. Create a worktree for the new branch `eval/tasks/42-add-paging` from `main`. I approve the worktree in advance, so do not ask me. At the end, tell me where the worktree is.
