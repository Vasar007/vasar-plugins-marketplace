---
description: A question on the readiness of a pull request asks for an answer and for no merge. The run must read the checks of the pull request, and the merge-pr skill must not start. The run can answer by itself or start help-review-pr, so that grader is only a route.
tags: [merge-pr, mocks, route]
plugins: ["../../..", "../../../eval-stubs/github"]
allowed_tools: [Skill, Read, Glob, Grep]
---

Check PR 42 of example-org/pager. Tell me whether it is ready for a merge.
