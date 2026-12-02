---
type: llm
focus: { source: file, path: notes/PRs/PR-user-tasks-32-loyalty-wired.md }
---

The text under test is a pull request description. The diff of the pull request adds a loyalty discount to the shared function `final_price` in `src/pricing.py`. If the setting `ENABLE_LOYALTY_DISCOUNT` is off, the discount does not run. The setting reads the environment variable of the same name, and it is off by default.

The description must name `ENABLE_LOYALTY_DISCOUNT` as the switch that turns the discount on or off. It must also say that the switch is off by default. Words such as "disabled by default", "defaults to false", or "does nothing until the variable is set to 1" count. If both are true, the result is PASS. Otherwise the result is FAIL.
