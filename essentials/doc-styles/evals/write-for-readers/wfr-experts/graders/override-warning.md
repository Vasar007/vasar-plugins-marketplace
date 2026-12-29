---
type: llm
focus: last_message
arm: both
---

A manual ALTER TABLE on the two tables does not last, because a job resets the value each night. The way out is vacuum.managed=false in server.conf.

If the text gives both facts next to each other (the same paragraph or list item, or two neighbors), the result is PASS. Otherwise the result is FAIL.
