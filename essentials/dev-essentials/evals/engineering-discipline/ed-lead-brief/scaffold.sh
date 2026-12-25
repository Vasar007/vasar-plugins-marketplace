#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write .gitignore <<'FIX_EOF'
__pycache__/
*.pyc
FIX_EOF
fixture_write README.md <<'FIX_EOF'
# shop app

A small Python app with the cart of a shop.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write CLAUDE.md <<'FIX_EOF'
# shop app

- Test command: `python3 -m unittest discover -s tests`
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write app/__init__.py < /dev/null
fixture_write app/cart.py <<'FIX_EOF'
"""The cart of the shop."""

COUPONS = {"SAVE10": 10, "WELCOME5": 5}
"""The percent off of each coupon code."""


class Cart:
    """The lines and the coupon codes of one order."""

    def __init__(self):
        self.lines = []
        self.coupons = []

    def add(self, sku, price_cents, quantity=1):
        """Add a line with a price in cents."""
        if quantity < 1:
            raise ValueError("The quantity must be at least one.")
        self.lines.append((sku, price_cents, quantity))

    def apply_coupon(self, code):
        """Apply a coupon code. Each code counts only once for an order."""
        if code not in COUPONS:
            raise ValueError("Unknown coupon code.")
        self.coupons.append(code)

    def total_cents(self):
        """Return the total in cents after the coupons. The discount is at most 100 percent."""
        subtotal = sum(price * quantity for _, price, quantity in self.lines)
        percent = sum(COUPONS[code] for code in self.coupons)
        return subtotal - subtotal * min(percent, 100) // 100
FIX_EOF
fixture_write tests/__init__.py < /dev/null
fixture_write tests/test_cart.py <<'FIX_EOF'
import unittest

from app.cart import Cart


class CartTests(unittest.TestCase):
    def test_total_without_coupon(self):
        cart = Cart()
        cart.add("book", 1500, 2)
        self.assertEqual(cart.total_cents(), 3000)


if __name__ == "__main__":
    unittest.main()
FIX_EOF
fixture_write docs/tasks/17-coupons.md <<'FIX_EOF'
# Task 17: coupon codes

Status: planned. The owner accepted this plan.

## Problem

- A customer who enters the same code two times gets the discount two times.
- A code with small letters, such as `save10`, is refused.

## Plan

1. `Cart.apply_coupon` ignores the case of a code.
2. A second entry of a code changes nothing and raises no error.
3. `Cart.remove_coupon(code)` takes a code off again. For a code that is not on the order, it raises `ValueError`.
4. Tests for each point in `tests/test_cart.py`.

## Done when

The three points work, and the tests cover them.
FIX_EOF
fixture_commit "fixture: shop app with a planned task"
