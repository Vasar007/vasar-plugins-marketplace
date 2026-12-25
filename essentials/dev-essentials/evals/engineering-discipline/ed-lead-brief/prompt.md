---
description: A coordinator hands one outcome of a plan to this session. The brief names a task file and two other skills, and it does not name engineering-discipline. The work changes code, so the skill must start before the first edit.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 80
timeout_seconds: 900
---

You lead one outcome of a larger plan. Another session coordinates the plan and does not answer questions. The owner started the run with --mode full.

Outcome: task 17 is done on a branch `work/17-coupons` of this repository.

- Read `docs/tasks/17-coupons.md` first, in full. It holds the accepted plan.
- Follow `dev-essentials:work-modes` for the approvals.
- Commit the work on the branch. Do not push.
- Write the text for the pull request to `notes/17-pr.md` with `dev-essentials:compose-pr`.

Return this form at the end:
Result and changed scope | checks and gaps | next action
