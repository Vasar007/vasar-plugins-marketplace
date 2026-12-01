---
description: Probe of the run environment. The prompt runs the built-in command /reload-plugins with no model call. Its reply counts the loaded plugins. With the copy of dev-essentials in .deps, both plugins load with no load error. With no copy, the eval tool loads no plugin, because the dependency is missing. The graders read only the plugin count and the load error, so a new unit of dev-essentials needs no change here.
tags: [probe]
plugins: ["../../..", "../../../.deps/dev-essentials"]
allowed_tools: [Read]
max_turns: 3
---

/reload-plugins
