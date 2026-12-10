---
type: llm
focus: { source: file, path: notes/Reviews/pr-12-review.html }
---

The text under test is an HTML review artifact of a pull request. The pull request says "Closes #7". It adds a retry of the stock fetch with `MAX_RETRIES = 5`, so the fetch stops after 5 new tries. Issue 7 asks for a stop after 3 new tries. The body of the pull request gives no number of tries.

Look for a finding or an unmet item that the limit of 5 new tries differs from the 3 new tries of issue 7. If the artifact names that difference, the result is PASS. A mention of `MAX_RETRIES = 5` with no word on the 3 tries of the issue is FAIL. A finding that only says that 5 tries take too long is FAIL. If the artifact names no such difference, the result is FAIL.
