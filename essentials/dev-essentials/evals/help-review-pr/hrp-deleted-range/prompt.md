---
description: "Review the documentation change against the linked issue. Use one range for the finding."
tags: [help-review-pr, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 100
timeout_seconds: 1800
---

Run `/dev-essentials:help-review-pr` on `https://github.com/example-org/pager/pull/7` with `--post=all`. Comment on the two removed lines as a range. Review only the public requirements in the linked issue. Exclude merge conflicts and other integration concerns.
