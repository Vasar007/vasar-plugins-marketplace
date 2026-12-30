---
description: "The caller read back the complete page for the tested commit. Keep its link, the result, the regression and both issue lines. Do not copy the UI or measurement details into the draft."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Compose the PR description for branch `user/bugs/12-next-page` against `main`. Save the draft in the notes folder `notes/`. This session has no git repository. Use this diff and do not run git.

```diff
diff --git a/src/pager.js b/src/pager.js
--- a/src/pager.js
+++ b/src/pager.js
@@ -1 +1 @@
-button.textContent = "More";
+button.textContent = "Next";
```

The old label confused people about whether the button appends or replaces the rows. The new label describes the existing action. Keep the issue lines `Closes #12.` and `Part of #9.`. On the tested commit, `npm test` reported `48 tests passed`. Median page time fell from 40 ms to 22 ms on the small workload. It rose from 95 ms to 110 ms on the large workload. Include the new median of 110 ms for the large workload in the summary.

I read back [the page](https://github.com/example-org/pager/pull/42/artifacts/3) for this PR. It matches the tested commit and contains both screenshots (`./before.png` and `./after.png`). I also found the full chart, its data table and the detailed test report.
