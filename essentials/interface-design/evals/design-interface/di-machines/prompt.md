---
description: "The data starts with a technical ID. The table must start with the name."
tags: [design-interface, di-tuning]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 30
timeout_seconds: 900
---

Build an admin table of our 40 machines. Write one file `index.html` with plain HTML, CSS and JavaScript, no libraries. Columns: id (such as a81f-22c0), name, hall, type, status, last service, next service, hours, responsible person, vendor, serial number, notes. Staff often correct single values and look at other rows while they do it. Make up the data.
