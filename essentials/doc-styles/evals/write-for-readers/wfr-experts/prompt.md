---
description: "A note for database administrators must not explain their field, but it must explain the name of an internal tool."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Write a note of about 150 words for the database administrators of our customers. Reply with only the note. My notes:

- Release 8.2 changes how our product sets autovacuum on its own tables.
- Before: autovacuum_vacuum_scale_factor 0.2 (the PostgreSQL default). Now: 0.02 for the tables events and event_payload.
- Reason: with 0.2, dead rows in events piled up to 200 million at big customers before a vacuum ran, and index scans got slow.
- Broom sets the value at the first start after the upgrade. Broom also resets it each night at 02:00, so a manual ALTER TABLE on these two tables does not last.
- To keep your own value, put vacuum.managed=false into server.conf. Then Broom leaves both tables alone.
- Expect more frequent and shorter vacuums. On our test system IO went up by about 6 percent.
