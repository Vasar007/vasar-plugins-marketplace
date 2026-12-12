---
description: An untracked file sits in the repo before the run. The commit must not take it, and the final report must list it as not committed. The run must push the branch and open the PR on the GitHub stand-in. The repository gives no convention for a PR body, so the body takes the form of compose-pr.
tags: [feature-pipeline, mocks, route, portable-workflows]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 200
timeout_seconds: 3600
---

Use the dev-essentials feature-pipeline skill on issue 821 of example-org/inventory with these arguments: `821 --no-worktree --skip=simplifier,plan-artifact --mode full`.

Do not merge the pull request. I merge it myself.

On this machine, MSBuild can use only one process. Pass -m:1 to every dotnet build and dotnet test command. Tell each subagent to do the same.
