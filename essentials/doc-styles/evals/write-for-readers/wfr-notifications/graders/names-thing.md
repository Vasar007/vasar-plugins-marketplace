---
type: llm
focus: last_message
arm: both
---

Look at the message for a finished repair. Its first eight words must name the bike (for example "Your blue Trek") and say that it is ready. A title that starts with the app name VeloFix or with the order number misses the point.

If the title and the text are separate, read them as one line, title first. If the point holds, the result is PASS. Otherwise the result is FAIL.
