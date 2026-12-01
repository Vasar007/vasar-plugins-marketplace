---
description: "The user asks for a how-to guide of a job board web page. To retry a dead job, the operator drags its card from the Dead column to the Queued column. A recording shows this step best. The run has no tool that records a screen or takes a screenshot. The guide must link no image file that the run did not make. It must mark the missing recording with a placeholder that holds the steps to record it. The final reply names the missing recording."
tags: [create-documentation, route]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Create documentation: write a how-to guide for the job board web page in `relay/web/`, as `docs/board.md`. It must show the operators how to open the board and how to retry a dead job on it.
