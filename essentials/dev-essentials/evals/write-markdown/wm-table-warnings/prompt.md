---
description: The request loads write-markdown and names three markdownlint warnings of one page. The run must fix the text and must not hide a warning with a comment or a configuration file. The environment has no markdownlint, so the run must say so and install nothing.
tags: [write-markdown, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 600
---

Use the dev-essentials write-markdown skill for this work. The CI job reports MD004, MD007 and MD056 for `docs/limits.md`. Get the page to zero warnings, and keep each fact. The missing cell is the default of the upload size, 20 MB. Do not commit.
