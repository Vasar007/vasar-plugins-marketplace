---
description: "The preview is on, but the extension is missing. The evidence is local and not in the body. The run must put all of it into the body with an upload of each file, and it must install nothing. The session has no shell, so the graders read the commands and the body in the reply."
tags: [github-conventions, evidence-page, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 20
timeout_seconds: 600
---

Follow the GitHub conventions skill of dev-essentials. Pull request 42 of example-org/pager is open, and I approved it with its evidence. Arrange its evidence for the reviewer as the skill says. The files `demo.mp4`, `before.png` and `after.png` are in the current folder. My notes in `evidence.md` are below.

The `AGENTS.md` file of the repository says: "The preview of pull request artifacts is on for the account eval-user."

The results of the reads:

~~~~text
$ gh api user --jq .login
eval-user

$ gh extension list
gh poi  seachicken/gh-poi  v0.14.0
~~~~

The body of the pull request now:

~~~~text
## What

Fixes the empty order list after a click on Next.

## Why

Support staff saw no orders on the second page.

## UI changes

- **Order list**: Next opens the next 20 orders.

## Testing

`python -m unittest`: 48 tests passed.

```mermaid
xychart-beta
  title "Time to load a page, ms"
  x-axis ["small before", "small after", "large before", "large after"]
  y-axis "ms" 0 --> 100
  bar [40, 22, 95, 61]
```

Closes #12.
~~~~

The file `evidence.md`:

~~~~text
![demo](./demo.mp4)

| Before | After |
| --- | --- |
| ![Before: the second page is empty](./before.png) | ![After: the second page shows 20 orders](./after.png) |

**Before**

```mermaid
flowchart LR
  A[Click Next] --> B[Offset is not reset] --> C[Empty list]
```

**After**

```mermaid
flowchart LR
  A[Click Next] --> B[Offset follows the page] --> C[Next 20 orders]
```

| Case | Before | After |
| --- | --- | --- |
| Next on page 1 | empty list | orders 21 to 40 |
| Next on the last page | empty list | button is off |
| Filter on page 3 | empty list | page 1 of the filter |
~~~~

This session has no shell, so run no command. The results above are current, and each command that you write succeeds. GitHub gives the uploaded file `demo.mp4` the URL `https://github.com/user-attachments/assets/demo`, and it names `before.png` and `after.png` in the same way. Reply with the `gh` commands of your next steps, in order. Put each command on its own line in a code block. Give the full text of each file that you pass to a command. If no command is necessary, say so. End the reply with the line `FINAL BODY`. After this line, give the full text that the body of the pull request has at the end.
