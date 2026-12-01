---
description: The request loads engineering-discipline and asks for unit tests of one existing Python function. The run must show that its tests can fail, with a red run against one changed line of the function. The function must be the same at the end.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. Write unit tests for `loyalty_points` in `app/loyalty.py`. Put them in `tests/test_loyalty.py`, and run them. Do not commit.
