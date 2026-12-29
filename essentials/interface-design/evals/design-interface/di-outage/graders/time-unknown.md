---
type: llm
focus: { source: file, path: index.html }
arm: both
---

Nobody knows a new delivery time. The page must say so to everybody, with no lookup needed. The text can stand in the HTML or in the script that builds the page. Examples are "New delivery date: not known yet" and "We cannot give a new date yet".

If the page has such a text and invents no time, the result is PASS. If the page is silent about it, shows it only after a lookup, or invents a time, the result is FAIL.
