---
description: A text outline of the flow of a planted order worker in plain Python code. The outline names each state and each route with its target. Each route has the file and the line that sets it. The outline marks the state that no code sets, and it adds no route that the code does not have.
tags: [create-html-artifact, route]
allowed_tools: [Skill, Read, Glob, Grep, Write]
max_turns: 40
timeout_seconds: 900
---

Draw the code flow of the order worker in src/orders as a text outline that I can read in the terminal: its states, their steps, and where each error goes. Save it to order-flow.md.
