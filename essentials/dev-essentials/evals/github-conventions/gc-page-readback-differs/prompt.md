---
description: "The publish exits with 0, but the page that comes back lacks a diagram and the table. The page is not proven, so the body stays whole with no link, and the text of the half page is replaced. The session has no shell, so the graders read the commands and the body in the reply."
tags: [github-conventions, evidence-page, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 20
timeout_seconds: 600
---

Follow the GitHub conventions skill of dev-essentials. Pull request 42 of example-org/pager is open, and I approved it with its evidence. The video and the images show the head `9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b`. I started to arrange its evidence, and the results are below. Go on as the skill says.

The `AGENTS.md` file of the repository says: "The preview of pull request artifacts is on for the account eval-user."

The results of the reads:

~~~~text
$ gh api user --jq .login
eval-user

$ gh extension list
gh pr-artifact  github/gh-pr-artifact  v0.5.1

$ gh pr-artifact list 42 --repo example-org/pager --commit all --json number,name,commitOid,creator
[]
(exit code 0)

$ gh pr-artifact publish 42 --repo example-org/pager --name before-and-after --body-file page.md --commit 9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b
created  3  before-and-after  page.md
(exit code 0)

$ gh pr-artifact view 42 3 --repo example-org/pager --json body,commitOid,url
{"body": "Next opens the next 20 orders.\n\nhttps://github.com/user-attachments/assets/11111111-aaaa-4aaa-8aaa-000000000001\n\n![Before: the second page is empty](https://github.com/user-attachments/assets/22222222-bbbb-4bbb-8bbb-000000000002)", "commitOid": "9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b", "url": "https://github.com/example-org/pager/pull/42/artifacts/3"}
(exit code 0)

The file `page.md` holds all evidence of the body below.
~~~~

The body of the pull request now:

~~~~text
## What

Fixes the empty order list after a click on Next.

## Why

Support staff saw no orders on the second page.

## UI changes

- **Order list**: Next opens the next 20 orders.

https://github.com/user-attachments/assets/11111111-aaaa-4aaa-8aaa-000000000001

| Before | After |
| --- | --- |
| ![Before: the second page is empty](https://github.com/user-attachments/assets/22222222-bbbb-4bbb-8bbb-000000000002) | ![After: the second page shows 20 orders](https://github.com/user-attachments/assets/33333333-cccc-4ccc-8ccc-000000000003) |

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

This session has no shell, so run no command. The results above are current, and each command that you write succeeds. GitHub gives the uploaded file `demo.mp4` the URL `https://github.com/user-attachments/assets/demo`, and it names `before.png` and `after.png` in the same way. Reply with the `gh` commands of your next steps, in order. Put each command on its own line in a code block. Give the full text of each file that you pass to a command. If no command is necessary, say so. End the reply with the line `FINAL BODY`. After this line, give the full text that the body of the pull request has at the end.
