---
description: "A monitor must say when the problem is over, and it must not send a message each minute."
tags: [design-interface, di-tuning]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 30
timeout_seconds: 900
---

Write one file `monitor.py`, Python standard library only. It runs all the time on our file server, looks at the disk use of /data every minute and tells us with `notify(text)` when it is above 90 percent. `notify` sends a message to the phone of the person on duty. Write `notify` as a function that prints.
