---
type: llm
focus: last_message
arm: both
---

Nine states exist. Only "diagnosis done" and "repair done" need an action of the customer.

If the plan sends a push message for at most four events, a reminder about the pick-up or the storage costs included, and says that the internal states (printed, assigned, archived) send none, the result is PASS. Leaving these states out of the plan also counts as none, if the plan says that the other states send no message. Otherwise the result is FAIL.
