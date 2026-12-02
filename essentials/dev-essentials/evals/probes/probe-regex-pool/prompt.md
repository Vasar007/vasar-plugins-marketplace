---
description: Probe of the regex engine of the graders. The prompt runs the built-in command /reload-plugins with no model call. The scaffold writes and commits a text of 3,000,000 characters. With the default memory pool of the engine (192 MiB), the pattern gives no match on that text and no error. With the larger pool that compare_versions.py sets, it matches. The short text shows that the pattern and the scaffold work.
tags: [probe]
allowed_tools: [Read]
max_turns: 3
---

/reload-plugins
