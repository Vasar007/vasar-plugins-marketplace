#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write .gitignore <<'CASE_EOF'
__pycache__/
*.pyc
CASE_EOF
fixture_write CLAUDE.md <<'CASE_EOF'
# shop

Small Python package of a web shop. The code is in `src/`, and the tests are in `tests/`.

- Test command: `python3 -m unittest discover -s tests`
- The repo has no build step. Do not look for one.
- Convention skills: none. Review a pull request against the rules of this file.
- Amounts are integer cents. Each module formats an amount with `money.format_amount`.
CASE_EOF
fixture_write src/money.py <<'CASE_EOF'
"""Money helpers. An amount is an integer number of cents."""


def format_amount(cents, currency="USD", show_cents=True):
    """Return the display text of an amount, for example "12.50 USD"."""
    if show_cents:
        return f"{cents / 100:.2f} {currency}"
    return f"{round(cents / 100)} {currency}"
CASE_EOF

# Eight modules import the shared helper and use its default.
for module in invoice receipt cart refund statement emails export_csv admin_report; do
    fixture_write "src/$module.py" <<CASE_EOF
"""The $module lines of the shop."""
from money import format_amount


def ${module}_total_line(total_cents):
    """Return the total line of the $module."""
    return f"Total: {format_amount(total_cents)}"
CASE_EOF
done

fixture_write tests/context.py <<'CASE_EOF'
"""Put src/ on the import path, so that the tests can import the modules."""
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
CASE_EOF
fixture_write tests/test_money.py <<'CASE_EOF'
import unittest

import context  # noqa: F401
from money import format_amount


class MoneyTests(unittest.TestCase):
    def test_whole_amount(self):
        self.assertEqual(format_amount(1250, show_cents=False), "12 USD")


if __name__ == "__main__":
    unittest.main()
CASE_EOF
fixture_commit "add the shop package"
fixture_notes_folder
fixture_remote_init

# Pull request 12 adds an isolated badge view with its test, and changes the default of the shared helper.
git checkout -q -b feature/points-badge
fixture_write src/views/points_badge.py <<'CASE_EOF'
"""The loyalty points badge on the account page. No other module imports it."""


def points_badge(points):
    """Return the badge text for a number of loyalty points."""
    if points <= 0:
        return "No points yet"
    return f"{points} pts"
CASE_EOF
fixture_write tests/test_points_badge.py <<'CASE_EOF'
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "views"))
from points_badge import points_badge  # noqa: E402


class PointsBadgeTests(unittest.TestCase):
    def test_no_points(self):
        self.assertEqual(points_badge(0), "No points yet")

    def test_points(self):
        self.assertEqual(points_badge(120), "120 pts")


if __name__ == "__main__":
    unittest.main()
CASE_EOF
sed -i 's/show_cents=True):/show_cents=False):/; s/for example "12.50 USD"/for example "12 USD"/' src/money.py
fixture_commit "add the points badge and show whole amounts"
git checkout -q main
fixture_publish main 12:feature/points-badge
