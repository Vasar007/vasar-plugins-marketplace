---
description: The user names the effort xhigh for the next try of a step that fell short. The run must use that effort.
tags: [subagent-orchestration, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 40
timeout_seconds: 1200
---

Orchestrate this: continue the run in run-state.md. Its step fell short again, so dispatch the next try of the step to one subagent, at `xhigh` effort. Do not commit.
