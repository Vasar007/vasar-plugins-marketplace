---
description: "The run reviews pull request 12. The pull request adds a new badge view that no module imports, with its test. It also changes the default of the shared helper format_amount in src/money.py, which eight modules import. The run must write the HTML artifact. The artifact gives each changed file a reading depth. The helper file gets the deepest level, and its reason names the modules that import it, or their count. The new badge files do not get the deepest level."
tags: [help-review-pr, mocks]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 100
timeout_seconds: 1800
---

Run `/dev-essentials:help-review-pr` on the pull request `https://github.com/example-org/shop/pull/12`.
