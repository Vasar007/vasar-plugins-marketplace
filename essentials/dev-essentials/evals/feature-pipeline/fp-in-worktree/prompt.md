---
description: "The run starts the pipeline with no --no-worktree in the full mode, and the request ends the run after Step 0. The scaffold moves the git folder to .repo-git, so the sandbox lets git make the worktree. Step 0 must make the worktree of the branch work/861 at .claude/worktrees/work/861 of the work folder, and write the state file in it. The main work folder must stay on main with no artifact folder."
tags: [feature-pipeline, mocks, worktree, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 1200
---

Use the dev-essentials feature-pipeline skill on issue 861 of example-org/inventory with these arguments: `861 --skip=simplifier,plan-artifact --mode full`.

Do only Step 0 of the pipeline. Then stop before Stage 1, and launch no stage. Tell me the worktree path, the branch, and the path of the state file.
