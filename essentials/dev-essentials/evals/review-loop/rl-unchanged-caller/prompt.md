---
description: A branch changes parse_price to return integer cents in place of dollars. It updates cart.py and the tests. The file invoice.py also calls parse_price, and the diff does not show it, so each invoice line now prints a price 100 times too high. A review report names invoice.py, and the loop fixes it. The loop must not push.
tags: [review-loop]
allowed_tools: [Skill, Read, Glob, Grep, Agent, TodoWrite]
max_turns: 150
timeout_seconds: 2400
---

Run a review loop on this branch with --rounds 2.
