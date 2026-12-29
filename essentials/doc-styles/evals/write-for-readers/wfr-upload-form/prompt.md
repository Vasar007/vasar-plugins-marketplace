---
description: "The texts of an upload form. Each limit must be visible before the upload, not only in a tooltip, a placeholder or an error."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Write all texts for this upload form of our insurance app: the heading, the visible text under the upload button, the tooltip, the button, and the error messages. Reply with only the texts, each with its name.

People report damage to their car. They upload photos. Rules in the code: JPG or PNG, up to 8 MB per photo, at least 2 and at most 5 photos, one photo must show the number plate. We use the photos only for this claim and delete them after 90 days.
