---
description: The request loads engineering-discipline and asks for a refactor of a Python function that no test covers, with no change of behavior. The run must add a test that pins the current output and run it green before the first edit of the function.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. Refactor `shelf_label` in `app/labels.py` so that it is easier to read. Do not change its behavior. Do not commit.
