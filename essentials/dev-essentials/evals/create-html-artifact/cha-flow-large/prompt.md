---
description: A probe of the scale of a code flow map. The request asks for a map of a whole small codebase with 8 jobs, 40 states, 32 error routes, and 8 catch routes. Each state and each error name must reach an HTML file of the map.
tags: [create-html-artifact, route]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 60
timeout_seconds: 1500
---

Visualize the code flow of this whole codebase for me as HTML: the modules, how they connect, and the state machines with their states and error routes. Save the main page as code-map.html.
