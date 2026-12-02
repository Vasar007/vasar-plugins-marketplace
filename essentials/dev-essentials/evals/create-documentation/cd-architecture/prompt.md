---
description: "The user asks for an architecture overview of a small job relay. A job goes from the command line through a scheduler and a queue with three backends to a worker. The worker posts the job with a sender and puts a failed job into a dead letter store. The repo lives on GitHub. The document must hold a mermaid flowchart that names each component. The flowchart names no component that the code does not have, and the document has a text alternative."
tags: [create-documentation, route]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit, TodoWrite]
max_turns: 40
timeout_seconds: 900
---

Create documentation: write an architecture overview of this repository for new developers, as `docs/architecture.md`. Explain the components and how a job moves through them.
