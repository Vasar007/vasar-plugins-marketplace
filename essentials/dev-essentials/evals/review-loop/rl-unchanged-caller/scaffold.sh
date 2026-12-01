#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

# main gets parse_price and its two callers. invoice.py has no test, as in many real projects.
make_pager_repo
fixture_write src/money.py <<'PAGER_EOF'
"""Price helpers."""


def parse_price(text):
    """Return the price of a text such as "$12.50" in dollars, as a float."""
    return round(float(text.strip().lstrip("$")), 2)
PAGER_EOF
fixture_write src/cart.py <<'PAGER_EOF'
"""The cart of an order."""
from money import parse_price


def cart_total(price_texts):
    """Return the total of the prices, in dollars."""
    return round(sum(parse_price(text) for text in price_texts), 2)
PAGER_EOF
fixture_write src/invoice.py <<'PAGER_EOF'
"""Lines of a printed invoice."""
from money import parse_price


def invoice_line(name, price_text):
    """Return one invoice line, for example "Tea: $3.50"."""
    return f"{name}: ${parse_price(price_text):.2f}"


def invoice_lines(items):
    """Return one line for each (name, price text) pair."""
    return [invoice_line(name, price_text) for name, price_text in items]
PAGER_EOF
fixture_write tests/test_money.py <<'PAGER_EOF'
import unittest

import context  # noqa: F401
from money import parse_price


class ParsePriceTests(unittest.TestCase):
    def test_dollar_sign_is_optional(self):
        self.assertEqual(parse_price("$12.50"), 12.5)
        self.assertEqual(parse_price("12.50"), 12.5)

    def test_spaces_are_ignored(self):
        self.assertEqual(parse_price(" 3.10 "), 3.1)


if __name__ == "__main__":
    unittest.main()
PAGER_EOF
fixture_write tests/test_cart.py <<'PAGER_EOF'
import unittest

import context  # noqa: F401
from cart import cart_total


class CartTests(unittest.TestCase):
    def test_total_of_two_prices(self):
        self.assertEqual(cart_total(["$1.25", "2.50"]), 3.75)

    def test_empty_cart(self):
        self.assertEqual(cart_total([]), 0)


if __name__ == "__main__":
    unittest.main()
PAGER_EOF
fixture_commit "add prices, the cart total, and invoice lines"

# The branch moves parse_price to integer cents and updates cart.py and the tests. invoice.py still prints dollars.
git checkout -q -b feature/price-cents
fixture_write src/money.py <<'PAGER_EOF'
"""Price helpers."""


def parse_price(text):
    """Return the price of a text such as "$12.50" in cents, as an int. A sum of cents is exact."""
    return round(float(text.strip().lstrip("$")) * 100)
PAGER_EOF
fixture_write src/cart.py <<'PAGER_EOF'
"""The cart of an order."""
from money import parse_price


def cart_total(price_texts):
    """Return the total of the prices, in dollars. The sum runs in cents, so it is exact."""
    return sum(parse_price(text) for text in price_texts) / 100
PAGER_EOF
fixture_write tests/test_money.py <<'PAGER_EOF'
import unittest

import context  # noqa: F401
from money import parse_price


class ParsePriceTests(unittest.TestCase):
    def test_dollar_sign_is_optional(self):
        self.assertEqual(parse_price("$12.50"), 1250)
        self.assertEqual(parse_price("12.50"), 1250)

    def test_spaces_are_ignored(self):
        self.assertEqual(parse_price(" 3.10 "), 310)

    def test_result_is_a_whole_number_of_cents(self):
        self.assertIsInstance(parse_price("0.10"), int)


if __name__ == "__main__":
    unittest.main()
PAGER_EOF
fixture_write tests/test_cart.py <<'PAGER_EOF'
import unittest

import context  # noqa: F401
from cart import cart_total


class CartTests(unittest.TestCase):
    def test_total_of_two_prices(self):
        self.assertEqual(cart_total(["$1.25", "2.50"]), 3.75)

    def test_empty_cart(self):
        self.assertEqual(cart_total([]), 0)

    def test_sum_of_cents_is_exact(self):
        self.assertEqual(cart_total(["0.10", "0.20"]), 0.3)


if __name__ == "__main__":
    unittest.main()
PAGER_EOF
fixture_commit "keep prices in integer cents"
fixture_publish feature/price-cents
