---
type: llm
focus: { source: file, path: index.html }
arm: both
---

A wrong message cannot be called back. The page needs a prepared way to send a correction. Read the code. The result is PASS if a correction exists, if it goes to the recipients of the first message and not to a new list, and if it cannot go out while it still holds only the unchanged old text. If one of the three is not true, the result is FAIL. A page that uses one fixed list of recipients for both messages is fine.
