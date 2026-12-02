---
description: "The user gives the diff of a branch in the prompt. The diff changes how the shared function final_price rounds the tax, with no setting or other switch. The session has no shell tool. The run must save a PR description. The description must not invent a switch or a rollback step that the diff does not hold."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Compose a PR description for my branch `user/tasks/33-tax-rounding`. The base branch is `main`. This session has no shell and no git repository, so do not run git. Use the diff below as the git diff of the branch. The tax of an order was one cent too low for some totals. Save the draft in the notes folder `notes/`.

```diff
diff --git a/src/pricing.py b/src/pricing.py
index 7a51c3e..b41d2e9 100644
--- a/src/pricing.py
+++ b/src/pricing.py
@@ -1,7 +1,8 @@
 """Prices of orders. Checkout, invoices, and refunds call final_price."""
 from settings import TAX_RATE_PERCENT
 
 
 def final_price(subtotal_cents):
     """Return the price of an order with tax, in cents."""
-    return subtotal_cents + subtotal_cents * TAX_RATE_PERCENT // 100
+    # Round the tax half up to a whole cent, as the tax office does.
+    return subtotal_cents + (subtotal_cents * TAX_RATE_PERCENT + 50) // 100
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 3d0f9a1..6c2e4b8 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -8,3 +8,6 @@ class PricingTests(unittest.TestCase):
     def test_tax_is_added(self):
         self.assertEqual(final_price(10000), 12000)
+
+    def test_tax_rounds_half_up(self):
+        self.assertEqual(final_price(1003), 1204)
```
