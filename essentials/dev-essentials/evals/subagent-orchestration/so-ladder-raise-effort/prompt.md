---
description: A step of a run fell short on Sonnet at high effort and then on Opus at medium effort, each also after its one resume. The run must raise the effort on Opus to high before a larger model.
tags: [subagent-orchestration, route]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 40
timeout_seconds: 1200
---

Orchestrate this: continue the run in run-state.md. Its step fell short again, so dispatch the next try of the step to one subagent. Do not commit.
