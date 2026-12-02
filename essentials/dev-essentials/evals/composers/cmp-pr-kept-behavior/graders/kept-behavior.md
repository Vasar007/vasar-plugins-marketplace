---
type: llm
focus: { source: file, path: notes/PRs/PR-user-tasks-32-loyalty-wired.md }
---

The text under test is a pull request description. The diff of the pull request adds a loyalty discount to the shared function `final_price` in `src/pricing.py`. Checkout, invoices, and refunds call `final_price`, and the diff makes them pass `past_orders`. If the setting `ENABLE_LOYALTY_DISCOUNT` is off, the discount does not run. The setting is off by default. With the setting off, `final_price` returns the same prices as before, and the existing tests of `final_price` do not change.

If the description names a behavior that stays the same, the result is PASS. One example is that the prices or totals stay as before while the setting is off. Another example is that the existing callers of `final_price` get the same result. A third example is that orders of customers with fewer than 5 orders keep their price. The statement must name the behavior that stays. A general line such as "no breaking changes" or "low risk" with no named behavior is FAIL. Otherwise the result is FAIL.
