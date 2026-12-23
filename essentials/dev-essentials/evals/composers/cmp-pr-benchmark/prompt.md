---
description: "The branch makes unique_rows faster for medium and large inputs and slower for small ones, and each input needs more memory. The file bench/samples.csv holds five raw samples of time and memory for each of three workloads, before and after. The prompt names the file, and it does not say how to show the result. A right PR description gives the values with units for each workload, names the slower case, and gives the spread or the sample count. It also shows the result as a chart that GitHub renders."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Compose a PR description for my branch `user/tasks/57-fast-dedupe`. The base branch is `main`. The nightly import takes too long on large feeds. I measured `unique_rows` on both branches, and the raw samples are in `bench/samples.csv`. Save the draft in the notes folder `notes/`.
