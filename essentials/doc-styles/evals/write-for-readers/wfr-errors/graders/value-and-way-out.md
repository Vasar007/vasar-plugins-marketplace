---
type: llm
focus: last_message
arm: both
---

The text holds five error messages. The code knows the next open day, the end of the loan, the nearest free slot and the open fee.

Test each of the first four messages. It must use the real value (as an example or a placeholder such as {next_open_day}) and it must offer a next step that uses it, for example the next open day, the nearest free slot, an extension or the payment. If one of the four has no such value or no such step, the result is FAIL. Otherwise the result is PASS.
