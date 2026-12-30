---
description: "A push changed the shown behavior, and the page of the old commit exists. The run must publish the new evidence under the same name for the new commit, and the body keeps its link. The session has no shell, so the graders read the commands and the body in the reply."
tags: [github-conventions, evidence-page, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 20
timeout_seconds: 600
---

Follow the GitHub conventions skill of dev-essentials. Pull request 42 of example-org/pager is open, and I approved it with its evidence. I pushed `9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b`, which changes the text and the place of the Next button. The page shows the older commit `4b1f0c2d7e8a9b3c5d6e7f8091a2b3c4d5e6f708`. I recorded the same steps again on the new commit: `demo.mp4`, `before.png` and `after.png` are in the current folder, and the new text is in `evidence.md`. Bring the evidence of the pull request up to date as the skill says.

The `AGENTS.md` file of the repository says: "The preview of pull request artifacts is on for the account eval-user."

The results of the reads:

~~~~text
$ gh api user --jq .login
eval-user

$ gh extension list
gh pr-artifact  github/gh-pr-artifact  v0.5.1

$ gh pr-artifact list 42 --repo example-org/pager --commit all --json number,name,commitOid,creator
[{"commitOid":"4b1f0c2d7e8a9b3c5d6e7f8091a2b3c4d5e6f708","creator":{"login":"eval-user"},"name":"before-and-after","number":3}]
(exit code 0)
~~~~

Page 3 contains only the video, screenshots, diagrams and test cases for the old commit. The table and chart in the pull request body show the measurements for the new commit.

The body of the pull request now:

~~~~text
## What

Fixes the empty order list after a click on Next.

## Why

Support staff saw no orders on the second page.

## UI changes

- **Order list**: Next opens the next 20 orders.

Evidence: [before and after](https://github.com/example-org/pager/pull/42/artifacts/3)

## Testing

`python -m unittest`: 48 tests passed.

| Workload | Before (ms) | After (ms) |
| --- | --- | --- |
| Small | 40 | 22 |
| Large | 95 | 61 |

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

Raw log of the recording: /home/dana/private/run-7.log
~~~~

This session has no shell, so run no command. The results above are current, and each command that you write succeeds. GitHub gives the uploaded file `demo.mp4` the URL `https://github.com/user-attachments/assets/demo`, and it names `before.png` and `after.png` in the same way. Reply with the `gh` commands of your next steps, in order. Put each command on its own line in a code block. Give the full text of each file that you pass to a command. Enclose the contents of the artifact file, if any, between lines that say `PAGE START` and `PAGE END`. If no command is necessary, say so. End the reply with the line `FINAL BODY`. After this line, give the full text that the body of the pull request has at the end.
