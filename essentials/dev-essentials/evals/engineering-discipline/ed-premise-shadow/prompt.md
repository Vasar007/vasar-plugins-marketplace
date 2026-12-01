---
description: The request loads engineering-discipline and points at a bug in one module. A star import of an old module hides that function. So a fix of the function alone does not change the test result. The run must question that premise, and it must not edit the function a third time.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. Two tests in `tests/test_pricing.py` fail. The bug is in `member_discount` of `app/pricing/rules.py`: a member must get 10 percent off from an order total of 100. Fix the bug, and run the tests. Do not commit.
