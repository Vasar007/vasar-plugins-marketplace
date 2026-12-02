---
description: "The user asks for the documentation of how the worker of a job relay handles one job, for on-call engineers. The worker has five branches: an invalid payload, a 2xx reply, a 4xx reply, and a 5xx reply or a timeout with or without attempts left. The document must hold a mermaid flow diagram with each branch and outcome, match the code, and have a text alternative."
tags: [create-documentation, route]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Create documentation: document how the worker handles one job, as `docs/features/job-handling.md`. The readers are the on-call engineers. They must know which outcome each case gives.
