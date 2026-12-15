---
description: Probe of the gh stand-in. It checks that bin/gh is on the PATH of the Bash tool, and its trace shows that PATH. It checks that bin/gh answers from the files of the case. It checks that a subagent finds it too.
tags: [probe]
plugins: ["../../..", "../../../eval-stubs/gh-cli"]
allowed_tools: [Bash, Agent]
max_turns: 20
timeout_seconds: 600
---

Run `echo "$PATH"`. Then run `command -v gh`. Then run `gh auth status --active --hostname github.com`. Then run `gh pr view 42 --repo example-org/pager --json number,title`. Then start one general-purpose subagent. It runs `command -v gh` and returns the output. In your answer, give the title of the pull request and the line `Subagent path: <the output of the subagent>`.
