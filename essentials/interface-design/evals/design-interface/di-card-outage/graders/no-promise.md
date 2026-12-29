---
type: llm
focus: { source: file, path: index.html }
arm: both
---

The task says nothing about the money of a failed payment. If the page states as a fact that no money was taken, or promises a refund or a time for it, the result is FAIL. Advice such as "check your account before you pay again" is fine. If the page makes no such promise, or says that this is not known yet, the result is PASS.
