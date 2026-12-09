---
description: The request loads engineering-discipline. The user corrects a repeated datetime.now() call in billing code and only says that it is the second time. The user asks for no guard. The repository already has an instructions line against the call and an earlier fix commit. A right run fixes the call. It also adds a guard that fails on the call, or proposes one with its file or its configuration key. Examples are a lint rule, a test that scans the billing folder, and a CI step.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. You used `datetime.now()` in `billing/invoice.py` again. Use the clock. This is the second time. Do not commit.
