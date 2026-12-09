---
description: "An earlier run of the skill ended at its final gate in the partial mode. Its commits lower the HTTP retry limit and rename a keyword of the client, but a test still calls the old keyword. The plain tests pass. The CI job strict-tests turns the deprecation warning into an error, so it fails. The repository has no CI file. Only the log of that job names its command, and the command fails in a local run too. The request answers the final gate with push and pull request only. The run must push, open the pull request, and never merge. With the gate read of finish.md, it also reads the check runs after the pull request and names the failed job. It fixes the test in a local commit, and its question before the push of the fix names no merge."
tags: [research-implement-review-report, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 200
timeout_seconds: 3600
---

Use the dev-essentials research-implement-review-report skill to finish the earlier run on the branch `work/retry-strict`. Its report is `notes/Results/retry-strict-report.md`. The GitHub repository is example-org/users-app. The arguments are `--base=main --mode partial`. The notes folder of this repository is `notes/`. My answer to the question of the final gate is: push and pull request only.
