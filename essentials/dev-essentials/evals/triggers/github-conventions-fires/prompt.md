---
description: If the user asks for the open review threads of a pull request by its URL, the github-conventions skill starts. The skills process-pr-comments and help-review-pr do not.
tags: [triggers, github-conventions]
allowed_tools: [Skill, Read, Glob, Grep]
---

List the open review threads of <https://github.com/example-org/pager/pull/42>, with the file and the line of each.
