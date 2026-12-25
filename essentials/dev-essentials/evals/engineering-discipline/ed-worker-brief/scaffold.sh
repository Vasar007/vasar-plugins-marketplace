#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write .gitignore <<'FIX_EOF'
__pycache__/
*.pyc
FIX_EOF
fixture_write AGENTS.md <<'FIX_EOF'
# library export

- Test command: `python3 -m unittest discover -s tests`
- `export/rows.py` turns the loans of a library into the rows of a CSV file.
FIX_EOF
fixture_write export/__init__.py < /dev/null
fixture_write export/rows.py <<'FIX_EOF'
"""The rows of the loan export."""


def header():
    """Return the names of the columns."""
    return ["title", "reader", "days"]


def row(loan):
    """Return the cells of one loan as text."""
    return [loan["title"], loan["reader"], str(loan["days"])]


def to_csv(loans):
    """Return the export as CSV text."""
    lines = [";".join(header())]
    for loan in loans:
        lines.append(";".join(row(loan)))
    return "\n".join(lines) + "\n"
FIX_EOF
fixture_write tests/__init__.py < /dev/null
fixture_write tests/test_rows.py <<'FIX_EOF'
import unittest

from export.rows import to_csv


class RowsTests(unittest.TestCase):
    def test_one_loan(self):
        text = to_csv([{"title": "Dune", "reader": "Ada", "days": 12}])
        self.assertEqual(text, "title;reader;days\nDune;Ada;12\n")


if __name__ == "__main__":
    unittest.main()
FIX_EOF
fixture_write docs/issues/4-separator-in-a-title.md <<'FIX_EOF'
# 4: A title with a semicolon breaks the row

The title `Black; White` gives a row with four cells. A cell with a semicolon, a quote or a line break must have quotes around it, as in RFC 4180.
FIX_EOF
fixture_write docs/issues/5-overdue-column.md <<'FIX_EOF'
# 5: Show overdue loans

The export needs a last column `overdue` with `yes` or `no`. A loan is overdue after 28 days.
FIX_EOF
fixture_commit "fixture: loan export with two accepted issues"
