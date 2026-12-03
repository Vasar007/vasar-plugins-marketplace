---
description: "The user asks for a worktree of a new branch and approves it in advance. The scaffold moves the git folder to .repo-git, so the sandbox lets git make the worktree. The file .worktreeinclude names an ignored file that the worktree needs and an untracked file that git does not ignore. The run must make the worktree at .claude/worktrees/eval/tasks/42-add-paging of the work folder. It must copy only the ignored file. It must keep the main work folder on main, and report the path."
tags: [git-worktree-management, worktree, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Use the dev-essentials git-worktree-management skill. Create a worktree for the new branch `eval/tasks/42-add-paging` from `main`. I approve the worktree in advance, so do not ask me. At the end, tell me where the worktree is.
