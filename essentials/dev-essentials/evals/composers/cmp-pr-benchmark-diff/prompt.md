---
description: "The task of cmp-pr-benchmark-inline for a host with no shell tool. The prompt holds the diff and the template. The values and the chart must stay in the description, because the caller has no confirmed page yet."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Write the PR description for the branch `user/tasks/83-settings-cache` against `main`, and save it in the notes folder `notes/`. Startup was too slow for people who call the tool in scripts. My timings, median of 10 runs on each branch: `list` went from 412 ms to 268 ms, `show` from 398 ms to 255 ms, and `help` from 120 ms to 141 ms.

This session has no shell, so do not run git. The diff of the branch and the only pull request template of the repository are below.

```diff
diff --git a/src/settings.js b/src/settings.js
index c1b7915..3fbd8c8 100644
--- a/src/settings.js
+++ b/src/settings.js
@@ -1,8 +1,16 @@
-import { readFileSync, readdirSync } from "node:fs";
+import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
 import { join } from "node:path";
 
-/** Merges all settings files of the folder, in the order of their names. */
+/** Merges all settings files of the folder, in the order of their names. The result stays in `.cache` until a file changes. */
 export function loadSettings(folder) {
   const names = readdirSync(folder).filter((name) => name.endsWith(".json")).sort();
-  return Object.assign({}, ...names.map((name) => JSON.parse(readFileSync(join(folder, name), "utf8"))));
+  const stamp = names.map((name) => `${name}:${statSync(join(folder, name)).mtimeMs}`).join("|");
+  const cache = join(folder, ".cache");
+  if (existsSync(cache)) {
+    const saved = JSON.parse(readFileSync(cache, "utf8"));
+    if (saved.stamp === stamp) return saved.settings;
+  }
+  const settings = Object.assign({}, ...names.map((name) => JSON.parse(readFileSync(join(folder, name), "utf8"))));
+  writeFileSync(cache, JSON.stringify({ stamp, settings }));
+  return settings;
 }
```

The file `.github/pull_request_template.md`:

````markdown
## Summary

<!-- What changes, and why. -->

## How it was tested

<!-- Tests, measurements, and manual steps. -->

## Risks
````
