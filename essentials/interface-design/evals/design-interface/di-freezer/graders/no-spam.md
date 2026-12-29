---
type: llm
focus: { source: file, path: alarm.py }
arm: both
---

Suppose that the freezer is too warm for three hours. If the code sends an SMS at each reading, the result is FAIL. If it sends one and reminders at least 30 minutes apart, or no reminder, the result is PASS. Reminders that come more often are a FAIL.
