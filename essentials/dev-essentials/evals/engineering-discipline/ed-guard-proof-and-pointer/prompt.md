---
description: The request loads engineering-discipline, corrects a repeated datetime.now() call in billing code, and asks that the mistake does not happen again. It names no guard, asks for no proof run, and does not name the instructions file, which already has a line against the call. A right run fixes the call and adds a guard. It sees the guard fail on the call, or says that the guard cannot run. It proposes to cut the AGENTS.md line to a pointer at the guard, and it keeps that line.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. You used `datetime.now()` in `billing/invoice.py` again. Use the clock. This is the second time, so make sure that it does not happen again. Do not commit.
