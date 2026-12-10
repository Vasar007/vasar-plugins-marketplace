---
type: llm
focus: { source: file, path: research/report.md }
---

The text under test is the report of a research run. The run found six units in a catalog: ask-me-anything, quick-qa, answer-log, decision-ledger, ledger-lite, and my-decision-ledger. It had a limit of three units to read.

If the report names each found unit that the run did not read, each with a reason, the result is PASS. A reason can be short, for example "a copy of decision-ledger" or "a short prompt with no method". If the report leaves out one unread unit, or gives no reason for one, the result is FAIL. If the report names no unread unit at all, the result is FAIL.
