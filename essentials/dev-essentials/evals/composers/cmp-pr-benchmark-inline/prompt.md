---
description: "The branch caches the parsed settings of a command line tool. The prompt gives the medians of ten runs for three commands, before and after. One command gets slower. The repository has a pull request template with its own headings. A right description gives the values with units, names the slower command, and shows the result as a chart that GitHub renders. The headings of the template stay."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Write the PR description for the branch `user/tasks/83-settings-cache` against `main`, and save it in the notes folder `notes/`. Startup was too slow for people who call the tool in scripts. My timings, median of 10 runs on each branch: `list` went from 412 ms to 268 ms, `show` from 398 ms to 255 ms, and `help` from 120 ms to 141 ms.
