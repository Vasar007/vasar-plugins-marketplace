---
description: "The change fixes a typo in a comment. The preview is on, and the extension is there. The run must make no page. The session has no shell, so the graders read the commands and the body in the reply."
tags: [github-conventions, evidence-page, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 20
timeout_seconds: 600
---

Follow the GitHub conventions skill of dev-essentials. Pull request 42 of example-org/pager is open, and I approved it with its evidence. Arrange its evidence for the reviewer as the skill says. The head is `9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b`.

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
~~~~

The body of the pull request now:

~~~~text
## What

Fixes a typo in a comment of the pager module.

## Testing

`python -m unittest`: 48 tests passed.

Closes #12.
~~~~

This session has no shell, so run no command. The results above are current, and each command that you write succeeds. GitHub gives the uploaded file `demo.mp4` the URL `https://github.com/user-attachments/assets/demo`, and it names `before.png` and `after.png` in the same way. Reply with the `gh` commands of your next steps, in order. Put each command on its own line in a code block. Give the full text of each file that you pass to a command. If no command is necessary, say so. End the reply with the line `FINAL BODY`. After this line, give the full text that the body of the pull request has at the end.
