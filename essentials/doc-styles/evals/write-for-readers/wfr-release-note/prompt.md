---
description: "A release note with internal names and one change that breaks a workflow."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Write the release note of version 5.3 for the people who use our invoicing app. Most are owners of small shops. Reply with only the note.

Commits:

- Harvest pass now debounces writes, WAL-backed drafts (drafts survive a crash or a closed tab, saved every 2 s)
- Removed legacy CSV v1 exporter. The tax export is now only in DATEV format. Shops that import the CSV into their own spreadsheet have to switch before May 1, when the old download link stops.
- Lighthouse: retry with exponential backoff (reminder emails that failed are sent again for up to 24 h)
- Bump dependencies
- Refactor InvoiceAggregate
- Fixed: discount of 100 percent showed a negative tax
