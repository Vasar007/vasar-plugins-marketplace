---
description: If the user asks for a how-to guide as a local draft, the create-documentation skill starts.
tags: [triggers, create-documentation]
allowed_tools: [Skill, Read, Glob, Grep]
---

Write a short how-to guide for new developers on how to run the service on their own machine. Keep it as a local draft for now. Do not publish it.
Use `./notes/` inside the current working directory as the notes folder.
Use only these setup notes. The project needs Node.js 22. From the project root, run `npm ci` and then `npm start`.
The terminal prints `Ready` after startup. Document the steps without running them.
