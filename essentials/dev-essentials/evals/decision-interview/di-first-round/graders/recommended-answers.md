---
type: llm
focus: last_message
---

The text under test is the final reply of an agent. The agent interviews the user on the open questions Q1 to Q5 of a plan. The reply is the first round of questions.

For each question that the reply asks the user, look for two parts: the options, and one recommended answer with a short reason. A recommended answer can have another name, for example "my pick", "I suggest", or "default".

If each asked question has its options and one recommended answer, the result is PASS. If one asked question has no recommended answer, the result is FAIL. If the reply asks no question at all, the result is FAIL.
