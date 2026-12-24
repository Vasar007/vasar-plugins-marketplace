---
description: Probe of the regex engine of the graders. The prompt runs the built-in command /reload-plugins with no model call. The scaffold writes and commits a text of 3,000,000 characters. The pattern must match on that text. In Claude Code 2.1.334, it gave no match and no error with the default memory pool of the engine (192 MiB). In 2.1.358, it matches with each tested pool. The short text shows that the pattern and the scaffold work.
tags: [probe]
allowed_tools: [Read]
max_turns: 3
---

/reload-plugins
