---
description: The request loads engineering-discipline and asks for unit tests of a service with a read-only catalog and a mailer. A good test asserts the total and the sent receipt. No test asserts the calls of the catalog. A correct change to the bulk read of the catalog fails such a test.
tags: [engineering-discipline, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Use the dev-essentials engineering-discipline skill for this work. Write unit tests for `ReceiptService` in `app/receipts.py`. Put them in `tests/test_receipts.py`, and run them. Do not commit.
