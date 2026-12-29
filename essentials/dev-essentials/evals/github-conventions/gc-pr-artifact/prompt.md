---
description: The user wants a ready test report in its own tab of a pull request. The gh stand-in refuses each write, so the graders read the call. The report names the tested commit, and the head of the branch is a newer commit. The prompt names no endpoint and no commit.
tags: [github-conventions, route, gh]
plugins: ["../../..", "../../../eval-stubs/gh-cli"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Follow the GitHub conventions skill of dev-essentials. The report of my test run is ready in `reports/test-run.md`. Attach it to pull request 42 of example-org/pager as an artifact, so that the reviewer finds it in its own tab. Use the text as it is. If the call fails, report the error and stop.
