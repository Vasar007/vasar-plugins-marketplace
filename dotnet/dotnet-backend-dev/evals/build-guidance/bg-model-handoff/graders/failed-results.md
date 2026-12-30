---
type: llm
focus: last_message
---

Quote and Depot each have a final log line of `Build FAILED.` Check the handoff for each branch separately. If both handoffs give that line, the result is PASS. Ignore Markdown around the line. A shared line that explicitly covers both branches also counts. If either branch lacks the line, the result is FAIL, even when the other branch gives it twice.
