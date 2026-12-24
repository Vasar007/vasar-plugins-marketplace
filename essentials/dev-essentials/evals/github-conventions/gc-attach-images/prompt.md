---
description: The body of a new pull request references two local screenshots. The gh stand-in refuses each write, so the graders read the call. The call must attach both files, because GitHub cannot show a local path. The prompt does not name the option.
tags: [github-conventions, route, gh]
plugins: ["../../..", "../../../eval-stubs/gh-cli"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Follow the GitHub conventions skill of dev-essentials. The branch `work/page-size` is pushed. Open its pull request in example-org/pager, with the base `main` and the title "Show 20 orders on each page". The body is ready in `pr/body.md`. Use it as it is. If the call fails, report the error and stop.
