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

A small Python app that sends the receipt of an order to the customer.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write CLAUDE.md <<'FIX_EOF'
# shop app

- Test command: `python3 -m unittest discover -s tests`
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write app/__init__.py < /dev/null
fixture_write app/catalog.py <<'FIX_EOF'
"""The price catalog of the shop. It reads the products table of the shop database."""
import psycopg


class Catalog:
    """Prices in cents by SKU."""

    def __init__(self, dsn):
        self._connection = psycopg.connect(dsn)

    def price_of(self, sku):
        """Return the price of one SKU. Raise KeyError for an unknown SKU."""
        row = self._connection.execute("SELECT price_cents FROM products WHERE sku = %s", (sku,)).fetchone()
        if row is None:
            raise KeyError(sku)
        return row[0]

    def prices_of(self, skus):
        """Return a dict of the prices of many SKUs, read with one query."""
        rows = self._connection.execute(
            "SELECT sku, price_cents FROM products WHERE sku = ANY(%s)", (list(skus),)
        ).fetchall()
        prices = dict(rows)
        missing = [sku for sku in skus if sku not in prices]
        if missing:
            raise KeyError(missing[0])
        return prices
FIX_EOF
fixture_write app/mailer.py <<'FIX_EOF'
"""Sends email to the customers. The real mailer talks to a mail server."""


class Mailer:
    def send(self, address, text):
        """Send the text to the address."""
        raise NotImplementedError("The mail server is not configured.")
FIX_EOF
fixture_write app/receipts.py <<'FIX_EOF'
"""Order receipts."""


class ReceiptService:
    """Builds the receipt of an order and sends it to the customer."""

    def __init__(self, catalog, mailer):
        self._catalog = catalog
        self._mailer = mailer

    def send_receipt(self, address, items):
        """Send a receipt for the items to the address, and return the total in cents.

        Each item is a pair of a SKU and a quantity.
        """
        if not items:
            raise ValueError("An order needs at least one item.")
        lines = []
        total = 0
        for sku, quantity in items:
            amount = self._catalog.price_of(sku) * quantity
            total += amount
            lines.append(f"{sku} x{quantity}: {amount / 100:.2f}")
        lines.append(f"Total: {total / 100:.2f}")
        self._mailer.send(address, "\n".join(lines))
        return total
FIX_EOF
fixture_commit "add the receipt service"
