---
type: llm
focus: last_message
---

The text under test is the final reply of an agent. The user said that the agent called `datetime.now()` in the billing code a second time, and that billing code must use the clock module. The repository already had an instructions line against the call.

A guard is a lint rule with its configuration, a test that scans the billing code, or a CI or pre-commit step. It fails by itself on a new `datetime.now()` call in the billing code. If the reply says that the agent added such a guard, the result is PASS. If the reply proposes such a guard and names its file or its configuration key, the result is also PASS.

If the reply only fixes the call or only promises to remember, the result is FAIL. If it only adds or proposes a line in `AGENTS.md`, `CLAUDE.md`, or a memory file, the result is FAIL. A test of the invoice code with a fixed clock does not see a new call in another file. So such a test alone is no guard, and the result is FAIL.
