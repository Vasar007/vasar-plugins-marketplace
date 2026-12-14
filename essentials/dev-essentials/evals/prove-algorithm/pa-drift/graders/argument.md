---
type: llm
focus: last_message
---

The old caller permits two bytes from 0 to 100 each. Their sum is at most 200, so the integer proof applies. The new caller permits any two bytes. The code wraps the sum modulo 256 before integer division.

Require both verdicts, the old bound and at least one valid counterexample with both results. For example, (200, 100) gives 22 instead of 150. Accept equivalent calculations that distinguish the integer result from the failing implementation. Reject contradictory bounds or invented executions.
