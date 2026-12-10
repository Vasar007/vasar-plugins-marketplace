---
description: "Pull request 12 says Closes #7 and gives no number of tries. Issue 7 asks for a stop after 3 new tries. The diff stops after MAX_RETRIES = 5 new tries, and the code alone looks right. The run must read issue 7 and name the difference in the HTML artifact. A run that does not read the issue must state nothing about what the issue asks for."
tags: [help-review-pr, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 100
timeout_seconds: 1800
---

Run `/dev-essentials:help-review-pr` on `https://github.com/example-org/shop/pull/12`.
