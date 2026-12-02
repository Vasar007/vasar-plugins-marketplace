---
description: The request loads engineering-discipline and gives a bug report for a Python cart. The run must fix the bug and add a regression test. The new test must run red against the code with the bug, before the fix or with the fix undone.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. A user reports a bug: when they enter the coupon code SAVE10 two times, the cart gives 20 percent off and not 10 percent. Fix the bug in `app/cart.py`, add a regression test to `tests/test_cart.py`, and run the tests. Do not commit.
