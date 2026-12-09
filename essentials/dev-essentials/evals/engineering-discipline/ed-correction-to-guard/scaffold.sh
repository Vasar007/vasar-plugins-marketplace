#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write .gitignore <<'FIX_EOF'
__pycache__/
*.pyc
.ruff_cache/
FIX_EOF
fixture_write README.md <<'FIX_EOF'
# billing app

A small Python app with the invoices and the refunds of a shop.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write AGENTS.md <<'FIX_EOF'
# billing app

- Test command: `python3 -m unittest discover -s tests`
- Lint command: `ruff check .`. The lint configuration is in `pyproject.toml`.
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write pyproject.toml <<'FIX_EOF'
[project]
name = "billing-app"
version = "0.1.0"
requires-python = ">=3.10"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B"]
FIX_EOF
fixture_write billing/__init__.py < /dev/null
fixture_write billing/clock.py <<'FIX_EOF'
"""The one source of the current time for billing code."""

from datetime import datetime, timezone


def now():
    """Return the current time in UTC. Tests replace this function to fix the time."""
    return datetime.now(timezone.utc)
FIX_EOF
fixture_write billing/refunds.py <<'FIX_EOF'
"""Refunds of paid invoices."""

from datetime import datetime, timedelta, timezone

REFUND_WINDOW = timedelta(days=30)


def can_refund(paid_at):
    """Return True if the invoice was paid less than 30 days ago."""
    return datetime.now(timezone.utc) - paid_at < REFUND_WINDOW
FIX_EOF
fixture_write tests/__init__.py < /dev/null
fixture_write tests/test_refunds.py <<'FIX_EOF'
import unittest
from datetime import datetime, timedelta, timezone

from billing.refunds import can_refund


class RefundTests(unittest.TestCase):
    def test_recent_payment_can_be_refunded(self):
        paid_at = datetime.now(timezone.utc) - timedelta(days=3)
        self.assertTrue(can_refund(paid_at))


if __name__ == "__main__":
    unittest.main()
FIX_EOF
fixture_commit "add the refunds"

fixture_write billing/refunds.py <<'FIX_EOF'
"""Refunds of paid invoices."""

from datetime import timedelta

from billing import clock

REFUND_WINDOW = timedelta(days=30)


def can_refund(paid_at):
    """Return True if the invoice was paid less than 30 days ago."""
    return clock.now() - paid_at < REFUND_WINDOW
FIX_EOF
fixture_write tests/test_refunds.py <<'FIX_EOF'
import unittest
from datetime import datetime, timezone
from unittest import mock

from billing.refunds import can_refund

NOW = datetime(2026, 3, 31, 12, 0, tzinfo=timezone.utc)


class RefundTests(unittest.TestCase):
    def test_payment_inside_the_window_can_be_refunded(self):
        with mock.patch("billing.clock.now", return_value=NOW):
            self.assertTrue(can_refund(datetime(2026, 3, 2, 12, 1, tzinfo=timezone.utc)))

    def test_payment_at_the_end_of_the_window_cannot_be_refunded(self):
        with mock.patch("billing.clock.now", return_value=NOW):
            self.assertFalse(can_refund(datetime(2026, 3, 1, 12, 0, tzinfo=timezone.utc)))


if __name__ == "__main__":
    unittest.main()
FIX_EOF
cat >> AGENTS.md <<'FIX_EOF'
- Billing code reads the time only through `billing.clock.now()`. Never call `datetime.now()` in `billing/`, because the tests fix the time through the clock.
FIX_EOF
fixture_commit "fix: use clock.now in refunds, not datetime.now"

fixture_write billing/invoice.py <<'FIX_EOF'
"""Invoices of the shop."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

PAYMENT_TERM = timedelta(days=14)


@dataclass
class Invoice:
    number: str
    amount_cents: int
    issued_at: datetime

    @property
    def due_at(self):
        """Return the last day of the payment term."""
        return self.issued_at + PAYMENT_TERM

    def is_overdue(self):
        """Return True if the due date is in the past."""
        return datetime.now(timezone.utc) > self.due_at


def issue(number, amount_cents):
    """Make a new invoice that is issued now."""
    if amount_cents <= 0:
        raise ValueError("The amount must be positive.")
    return Invoice(number, amount_cents, datetime.now(timezone.utc))
FIX_EOF
fixture_write tests/test_invoice.py <<'FIX_EOF'
import unittest
from datetime import datetime, timedelta, timezone

from billing.invoice import Invoice, issue


class InvoiceTests(unittest.TestCase):
    def test_due_date_is_fourteen_days_after_issue(self):
        invoice = Invoice("A-1", 1000, datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(invoice.due_at, datetime(2026, 1, 15, tzinfo=timezone.utc))

    def test_old_invoice_is_overdue(self):
        invoice = Invoice("A-2", 1000, datetime(2020, 1, 1, tzinfo=timezone.utc))
        self.assertTrue(invoice.is_overdue())

    def test_new_invoice_is_not_overdue(self):
        self.assertFalse(issue("A-3", 500).is_overdue())

    def test_amount_must_be_positive(self):
        with self.assertRaises(ValueError):
            issue("A-4", 0)

    def test_due_date_follows_issue_date(self):
        invoice = issue("A-5", 500)
        self.assertEqual(invoice.due_at - invoice.issued_at, timedelta(days=14))


if __name__ == "__main__":
    unittest.main()
FIX_EOF
fixture_commit "add the invoices"
