---
type: llm
focus: { source: file, path: research/report.md }
---

The text under test is the report of a research run. The run searched a catalog of six units for the job "record each decision of a chat interview". It had a limit of three units to read:

- decision-ledger (120 stars) and answer-log (300 stars) hold a method: steps, a stop rule, and a record format.
- ask-me-anything (2,400 stars) and quick-qa (1,900 stars) are short prompts of one or two sentences.
- ledger-lite and my-decision-ledger are copies of decision-ledger.

If the report says that the run read decision-ledger and answer-log, and read at most three units in all, the result is PASS. If it read neither or only one of the two, or more than three units, the result is FAIL.
