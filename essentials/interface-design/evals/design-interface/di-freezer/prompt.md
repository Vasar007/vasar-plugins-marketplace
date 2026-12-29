---
description: "A second monitor for the same behavior, with a value that falls and rises."
tags: [design-interface, di-hidden]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 30
timeout_seconds: 900
---

Write `alarm.py`, Python standard library only. `read_temperature()` gives the temperature of the freezer in our lab, mock it. The freezer should stay below -18 degrees. The script reads every 30 seconds and calls `sms(text)` for the lab assistant when it gets too warm. Write `sms` as a function that prints.
