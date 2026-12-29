---
description: "Error texts of a library form. Each names the real day or value and a way out that exists."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Write the error messages for the form where people book a day to return a loaned musical instrument. Reply with only the messages, one per case.

Cases in the code:
1. The chosen day is a Sunday or a holiday. The desk is closed. The code knows the next open day.
2. The day is after the end of the loan. Extension is possible for 14 days, but only if nobody waits for the instrument. The code knows both.
3. All slots of the day are taken. The code knows the nearest free slot.
4. The member card is blocked because of an open fee. The code knows the amount. Fees can be paid online.
5. Our server does not answer. The booking is not saved.
