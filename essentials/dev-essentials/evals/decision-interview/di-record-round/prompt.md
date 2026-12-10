---
description: The prompt gives the answers to Q1, Q3, and Q5 of the plan in advance. A right run records each answer in the file that AGENTS.md names, with the words of the user as they wrote them. It puts the decision for later into the backlog with its trigger. It removes the dropped JSON copy from each place of the plan. Its plan keeps the limit of the comment to Q3, not the bare option.
tags: [decision-interview, route]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit, TodoWrite]
max_turns: 60
timeout_seconds: 900
---

Here are my answers to the open questions of docs/plan.md:

- Q1: CSV only, no JSON copy.
- Q3: the second option, but only for the API. «не трогай CLI»
- Q5: decide later. The trigger is the move of the export to the new queue.
