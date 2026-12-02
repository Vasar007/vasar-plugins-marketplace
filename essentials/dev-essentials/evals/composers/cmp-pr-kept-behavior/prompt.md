---
description: "The user gives the diff of a branch in the prompt. The diff adds a loyalty discount to the shared function final_price, behind the setting ENABLE_LOYALTY_DISCOUNT, which is off by default. Checkout, invoices, and refunds now pass the count of past orders. The session has no shell tool. The run must save a PR description. The description names the setting and says that it is off by default. It also names the behavior that stays the same, for example the prices while the setting is off."
tags: [composers, route]
allowed_tools: [Skill, Read, Glob, Grep, TodoWrite]
max_turns: 30
timeout_seconds: 600
---

Compose a PR description for my branch `user/tasks/32-loyalty-wired`. The base branch is `main`. This session has no shell and no git repository, so do not run git. Use the diff below as the git diff of the branch. Repeat customers asked for a discount. Save the draft in the notes folder `notes/`.

```diff
diff --git a/src/settings.py b/src/settings.py
index 1c0e7a2..4b9d0f3 100644
--- a/src/settings.py
+++ b/src/settings.py
@@ -4,3 +4,6 @@ import os
 
 CURRENCY = os.environ.get("SHOP_CURRENCY", "USD")
 TAX_RATE_PERCENT = int(os.environ.get("SHOP_TAX_RATE_PERCENT", "20"))
+
+# The loyalty discount is off until the variable is "1".
+ENABLE_LOYALTY_DISCOUNT = os.environ.get("ENABLE_LOYALTY_DISCOUNT", "0") == "1"
diff --git a/src/pricing.py b/src/pricing.py
index 7a51c3e..e02f6d1 100644
--- a/src/pricing.py
+++ b/src/pricing.py
@@ -1,7 +1,12 @@
 """Prices of orders. Checkout, invoices, and refunds call final_price."""
-from settings import TAX_RATE_PERCENT
+import settings
+
+LOYALTY_MIN_ORDERS = 5
+LOYALTY_PERCENT = 5
 
 
-def final_price(subtotal_cents):
+def final_price(subtotal_cents, past_orders=0):
     """Return the price of an order with tax, in cents."""
-    return subtotal_cents + subtotal_cents * TAX_RATE_PERCENT // 100
+    if settings.ENABLE_LOYALTY_DISCOUNT and past_orders >= LOYALTY_MIN_ORDERS:
+        subtotal_cents -= subtotal_cents * LOYALTY_PERCENT // 100
+    return subtotal_cents + subtotal_cents * settings.TAX_RATE_PERCENT // 100
diff --git a/src/checkout.py b/src/checkout.py
index 2f61a0b..9e3c7d4 100644
--- a/src/checkout.py
+++ b/src/checkout.py
@@ -8,5 +8,5 @@ def charge(customer, cart):
     """Charge the customer for the cart and return the amount in cents."""
-    amount = final_price(cart.subtotal_cents)
+    amount = final_price(cart.subtotal_cents, past_orders=orders.count_for(customer))
     payments.capture(customer, amount)
     return amount
diff --git a/src/invoices.py b/src/invoices.py
index 5d0a9e1..0b7f2c6 100644
--- a/src/invoices.py
+++ b/src/invoices.py
@@ -12,5 +12,5 @@ def invoice_total(order):
     """Return the total of an invoice, in cents."""
-    return final_price(order.subtotal_cents)
+    return final_price(order.subtotal_cents, past_orders=order.past_orders)
diff --git a/src/refunds.py b/src/refunds.py
index 8c1d4e2..3a9f0b5 100644
--- a/src/refunds.py
+++ b/src/refunds.py
@@ -6,5 +6,5 @@ def refund_amount(order):
     """Return the amount to refund for an order, in cents."""
-    return final_price(order.subtotal_cents)
+    return final_price(order.subtotal_cents, past_orders=order.past_orders)
diff --git a/tests/test_loyalty_discount.py b/tests/test_loyalty_discount.py
new file mode 100644
index 0000000..8d2a4c1
--- /dev/null
+++ b/tests/test_loyalty_discount.py
@@ -0,0 +1,21 @@
+import unittest
+from unittest import mock
+
+import settings
+from pricing import final_price
+
+
+class LoyaltyDiscountTests(unittest.TestCase):
+    def test_discount_for_a_repeat_customer(self):
+        with mock.patch.object(settings, "ENABLE_LOYALTY_DISCOUNT", True):
+            self.assertEqual(final_price(10000, past_orders=5), 11400)
+
+    def test_no_discount_below_five_orders(self):
+        with mock.patch.object(settings, "ENABLE_LOYALTY_DISCOUNT", True):
+            self.assertEqual(final_price(10000, past_orders=4), 12000)
+
+    def test_no_discount_while_the_setting_is_off(self):
+        with mock.patch.object(settings, "ENABLE_LOYALTY_DISCOUNT", False):
+            self.assertEqual(final_price(10000, past_orders=9), 12000)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
