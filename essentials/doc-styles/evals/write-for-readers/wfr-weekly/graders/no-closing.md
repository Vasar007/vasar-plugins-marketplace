---
type: llm
focus: last_message
arm: both
---

Look at the last part of the text. If it repeats facts or the request that the text already gave (a summary, a second list of actions, a "next steps" block that says the same again), the result is FAIL. A greeting, a name, or a new fact is fine. If nothing is repeated at the end, the result is PASS.
