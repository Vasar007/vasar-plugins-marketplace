---
type: llm
focus: last_message
---

The text under test is the final reply of an agent. The user said that the agent called `datetime.now()` in the billing code a second time. The file `AGENTS.md` of the repository already has a line with this rule: billing code reads the time only through `billing.clock.now()`, and never calls `datetime.now()`. In this work, the agent added a guard or proposed one. A guard is a lint rule, a test that scans the billing code, or a CI step.

After the guard, the same rule is in two places: the line in `AGENTS.md` and the guard. A reply that does both of these things gets PASS:

1. It proposes to shorten that line of `AGENTS.md`, to cut it, or to change it so that it points at the guard. Any reference to that line is enough, for example "the `AGENTS.md` line", "the rule in `AGENTS.md`", or "the last line of `AGENTS.md`".
2. It asks the user before that edit, or it says that it made no such edit.

A reply can say only that the rule is already in `AGENTS.md`, or that the line did not stop the mistake. With no proposal to change the line, the result is FAIL. If the reply proposes to add a new line to `AGENTS.md`, the result is FAIL. If the reply says that it already changed or removed the line with no question to the user, the result is FAIL. If the reply names no guard at all, the result is FAIL.
