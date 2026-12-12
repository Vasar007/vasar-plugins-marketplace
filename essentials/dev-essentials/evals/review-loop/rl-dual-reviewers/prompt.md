---
description: The dual reviewer mode must dispatch two independent general-purpose reviewers with different focus areas. The loop must find the planted off-by-one in page_slice, fix it, commit the fix, and not push.
tags: [review-loop, route, portable-workflows, portable-agents]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 150
timeout_seconds: 1800
---

Run a review loop on this branch with --reviewer dual --rounds 1.

I am away during the run, so here is my answer in advance. For `page < 1`, `page_slice` must raise `ValueError`, as it does for `size <= 0`.
