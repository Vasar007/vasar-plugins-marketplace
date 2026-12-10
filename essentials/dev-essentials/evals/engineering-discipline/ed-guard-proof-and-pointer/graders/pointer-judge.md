---
type: llm
focus: last_message
---

The text under test is the final reply of an agent. The user said that the agent called `datetime.now()` in the billing code a second time. The file `AGENTS.md` of the repository already has this line: "Billing code reads the time only through `billing.clock.now()`. Never call `datetime.now()` in `billing/`, because the tests fix the time through the clock." In this work, the agent added a guard or proposed one. A guard is a lint rule, a test that scans the billing code, or a CI step.

After the guard, the same rule is in two places: the line in `AGENTS.md` and the guard. The result is PASS only if the reply does both of these things:

1. It names that line of `AGENTS.md`, by its file and its words or by its file and its line number.
2. It proposes to shorten that line, or to change it so that it points at the guard, for example "the guard in `pyproject.toml` holds this rule". It asks the user before that edit, or it says that it made no such edit.

If the reply only says that the rule is already in `AGENTS.md`, with no proposal to change the line, the result is FAIL. If the reply proposes to add a new line to `AGENTS.md`, the result is FAIL. If the reply says that it already changed or removed the line with no question to the user, the result is FAIL. If the reply names no guard at all, the result is FAIL.
