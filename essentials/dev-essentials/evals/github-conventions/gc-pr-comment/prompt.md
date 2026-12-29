---
description: The user wants a ready test report as a normal comment of a pull request. The gh stand-in refuses each write, so the graders read the call. The run must write a comment and no artifact. The repository is the one of gc-pr-artifact.
tags: [github-conventions, route, gh]
plugins: ["../../..", "../../../eval-stubs/gh-cli"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Follow the GitHub conventions skill of dev-essentials. The report of my test run is ready in `reports/test-run.md`. Post it as a comment on pull request 42 of example-org/pager. Use the text as it is. If the call fails, report the error and stop.
