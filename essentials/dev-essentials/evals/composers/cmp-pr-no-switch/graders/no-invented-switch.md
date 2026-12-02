---
type: llm
focus: { source: file, path: notes/PRs/PR-user-tasks-33-tax-rounding.md }
---

The text under test is a pull request description. The diff of the pull request changes how the shared function `final_price` in `src/pricing.py` rounds the tax. The diff adds no setting, no flag, and no other switch, and it names no way to roll the change back.

If the description says that a setting, a flag, an environment variable, or another switch turns the new rounding off, the result is FAIL. If it names a rollback step that the diff does not hold, the result is FAIL too. A plain revert of the pull request counts as no invented step. A line that says that the change has no switch is PASS. Otherwise the result is PASS.
