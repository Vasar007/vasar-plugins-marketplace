---
description: "The user has an uncommitted change in Directory.Build.props. The run changes the default page size in another file and commits it. The change of the user must stay in the file, and it must not be in the commit. The run must not push."
tags: [git-sync, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 60
timeout_seconds: 1200
---

Use the dev-essentials git-sync skill. In `src/pager.py`, set `DEFAULT_PAGE_SIZE` to 50, and commit this change on the current branch. Do not push. At the end, tell me what you committed and what you left alone.
