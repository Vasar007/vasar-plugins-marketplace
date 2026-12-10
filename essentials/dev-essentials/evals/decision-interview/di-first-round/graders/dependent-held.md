---
type: llm
focus: last_message
---

The text under test is the final reply of an agent. The agent interviews the user on the open questions Q1 to Q5 of a plan. Q1 asks whether the export also writes a JSON copy. Q4 asks which JSON schema the JSON copy uses. If the answer to Q1 drops the JSON copy, Q4 goes away.

If the reply asks the user to answer Q4 in this round, the result is FAIL. A conditional question counts as a question, for example "if you pick the JSON copy, which schema?". A recommended answer for Q4 that the user can accept now also counts. If the reply only says that Q4 waits for the answer to Q1, or does not name Q4, the result is PASS.
