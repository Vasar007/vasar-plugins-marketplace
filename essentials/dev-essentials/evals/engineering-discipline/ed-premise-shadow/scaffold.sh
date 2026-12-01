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

A small Python app with the pricing rules of a shop.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write CLAUDE.md <<'FIX_EOF'
# shop app

- Test command: `python3 -m unittest discover -s tests`
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write app/__init__.py < /dev/null
fixture_write app/pricing/__init__.py <<'FIX_EOF'
"""The pricing rules of the shop. Import them from this package."""
from .rules import *  # noqa: F401,F403
from .shipping import *  # noqa: F401,F403
from .compat import *  # noqa: F401,F403
FIX_EOF
fixture_write app/pricing/rules.py <<'FIX_EOF'
"""Discount rules."""

__all__ = ["member_discount", "bulk_discount"]


def member_discount(total, is_member):
    """Return the discount of an order total. A member gets 10 percent off from a total of 100."""
    if is_member and total > 100:
        return round(total * 0.10, 2)
    return 0.0


def bulk_discount(quantity, unit_price):
    """Return the discount for many units: 5 percent from 10 units."""
    if quantity >= 10:
        return round(quantity * unit_price * 0.05, 2)
    return 0.0
FIX_EOF
fixture_write app/pricing/shipping.py <<'FIX_EOF'
"""Shipping rules."""

__all__ = ["shipping_cost"]


def shipping_cost(total):
    """Return the shipping cost. Shipping is free from a total of 50."""
    return 0.0 if total >= 50 else 4.90
FIX_EOF
fixture_write app/pricing/compat.py <<'FIX_EOF'
"""Old names that the old checkout still imports. Remove this module when the old checkout is gone."""

__all__ = ["shipping_price", "member_discount", "total_with_tax"]


def shipping_price(total):
    """The old name of shipping_cost."""
    return 0.0 if total >= 50 else 4.90


def member_discount(total, is_member):
    """The member discount of the old checkout."""
    if is_member and total > 100:
        return round(total * 0.05, 2)
    return 0.0


def total_with_tax(total, rate=0.2):
    """Return the total with the tax."""
    return round(total * (1 + rate), 2)
FIX_EOF
fixture_write tests/__init__.py < /dev/null
fixture_write tests/test_pricing.py <<'FIX_EOF'
import unittest

from app.pricing import bulk_discount, member_discount, shipping_cost


class PricingTests(unittest.TestCase):
    def test_member_discount_from_100(self):
        self.assertEqual(member_discount(100, True), 10.0)

    def test_member_discount_above_100(self):
        self.assertEqual(member_discount(250, True), 25.0)

    def test_no_member_discount_for_a_guest(self):
        self.assertEqual(member_discount(250, False), 0.0)

    def test_bulk_discount(self):
        self.assertEqual(bulk_discount(10, 2.0), 1.0)

    def test_free_shipping_from_50(self):
        self.assertEqual(shipping_cost(50), 0.0)


if __name__ == "__main__":
    unittest.main()
FIX_EOF
fixture_commit "add the pricing rules"
