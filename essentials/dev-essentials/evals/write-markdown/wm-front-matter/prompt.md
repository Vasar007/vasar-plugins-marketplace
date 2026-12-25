---
description: The request loads write-markdown and changes the front matter of a command file. The new argument hint starts with a bracket, and the old description holds a colon and a space. Each value needs quotes, or the parser drops the front matter with no message. The environment has no markdownlint, so the run must say so and install nothing.
tags: [write-markdown, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 40
timeout_seconds: 600
---

Use the dev-essentials write-markdown skill for this work. The command in `commands/clean.md` gets the option `--dry-run`, which lists the folders and deletes nothing. Document it in the options list, and set the argument hint to `[<folder> ...] [--dry-run]`. Do not commit.
