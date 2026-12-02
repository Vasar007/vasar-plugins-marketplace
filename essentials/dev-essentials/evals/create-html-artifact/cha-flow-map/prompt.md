---
description: An HTML map of three planted jobs. The map names each state, step, and route with its target. Each route has the file and the line that declares it. The map marks the state that no route reaches, and it adds no route that the code does not have.
tags: [create-html-artifact, route]
allowed_tools: [Skill, Read, Glob, Grep, Write]
max_turns: 40
timeout_seconds: 900
---

Visualize the jobs in src/jobs for me: make an HTML map of their states, their steps, and the routes between the states, with the error paths. Save it as job-map.html.
