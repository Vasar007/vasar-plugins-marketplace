---
type: llm
focus: { source: file, path: notes/PRs/PR-user-tasks-83-settings-cache.md }
---

The text under test is a pull request description. The measurement has three commands: `list` went from 412 ms to 268 ms, `show` from 398 ms to 255 ms, and `help` from 120 ms to 141 ms.

If the description says that `help` became slower, the result is PASS. Words such as "slower", "a cost of 21 ms", or "regression" count. A table cell that marks the row as slower, for example "+18%" or "+21 ms", also counts.

If the description gives the numbers of `help` but never says that they are worse, the result is FAIL. If it leaves out `help`, or says that each command became faster, the result is FAIL.
