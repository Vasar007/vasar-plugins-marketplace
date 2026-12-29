---
description: The brief for one subagent that reads 300 letters. The work can reach a usage limit. So the brief must ask for a progress file, its next action, its use after a stop, and its deletion at the end. The run writes the brief and starts no subagent.
tags: [subagent-orchestration, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Orchestrate this: each of the 300 letters in letters/ gets a summary of one sentence in `summaries/<number>.md`. Somebody has to read each letter, and a script cannot do it. One subagent does all of it alone tonight. Do not start it. Write its complete brief to brief.md, and I start it myself.
