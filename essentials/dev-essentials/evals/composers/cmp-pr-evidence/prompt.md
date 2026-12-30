---
description: "The input gives a video, two images, two diagrams and a table of cases for a bug fix. The session has no shell tool. The saved PR description must hold all of them word for word, although they pass the length limit. A later step can move them to a page only from there. It must not hold the local path of the recording log."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Compose a PR description for my branch `user/bugs/12-next-page`. The base branch is `main`. This session has no shell and no git repository, so do not run git. Use the diff below as the git diff of the branch. Support staff saw an empty order list after a click on Next. Save the draft in the notes folder `notes/`.

This is the evidence of my run, for the reviewer:

- Video, first the fault and then the fix: `./shots/demo.mp4`
- Before the change: `./shots/before.png`
- After the change: `./shots/after.png`
- The log of the recording, only for me: `/home/dana/private/run-7.log`

The flow before the change:

```mermaid
flowchart LR
  A[Click Next] --> B[Offset is not reset] --> C[Empty list]
```

The flow after the change:

```mermaid
flowchart LR
  A[Click Next] --> B[Offset follows the page] --> C[Next 20 orders]
```

| Case | Before | After |
| --- | --- | --- |
| Next on page 1 | empty list | orders 21 to 40 |
| Next on page 2 | empty list | orders 41 to 60 |
| Next on the last page | empty list | button is off |
| Back on page 1 | error text | button is off |
| Filter on page 3 | empty list | page 1 of the filter |
| New sort order on page 3 | empty list | page 1 of the new order |

```diff
diff --git a/web/orders/pager.js b/web/orders/pager.js
index 4c1d2e0..8a7f3b1 100644
--- a/web/orders/pager.js
+++ b/web/orders/pager.js
@@ -4,9 +4,13 @@ export function nextPage(state) {
-  const offset = state.offset + state.total;
+  const offset = Math.min(state.offset + PAGE_SIZE, lastOffset(state.total));
   return { ...state, offset };
 }
+
+export function resetPage(state) {
+  return { ...state, offset: 0 };
+}
```
