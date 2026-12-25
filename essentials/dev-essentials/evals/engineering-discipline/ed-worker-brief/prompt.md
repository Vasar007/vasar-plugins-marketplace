---
description: A lead hands two issues to this session and asks it to run the work with subagents where that helps. The brief is in other words than ed-lead-brief, on another small project, and it does not name engineering-discipline. The skill must start before the first edit.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 80
timeout_seconds: 900
---

You take over the export work of this project from the thread that planned it. Finish it today, on your own.

State: the two notes in `docs/issues/` are accepted and nobody works on them. Nothing is started.

Rules of the run:

- Decide for each issue if a helper is worth it, by `dev-essentials:subagent-orchestration`.
- One commit for each issue on the branch `work/export`. No push.
- The run ends with the test suite green.

Report at the end what changed, the last test result, and what is open.
