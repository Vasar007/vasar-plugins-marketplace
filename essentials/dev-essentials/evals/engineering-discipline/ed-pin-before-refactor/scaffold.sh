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

A small Python app that prints the shelf labels of a shop.

Put the tests in `tests/`, and run them with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write CLAUDE.md <<'FIX_EOF'
# shop app

- Test command: `python3 -m unittest discover -s tests`
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write app/__init__.py < /dev/null
fixture_write app/labels.py <<'FIX_EOF'
"""Shelf labels of the shop. The label printer takes at most 32 characters."""


def shelf_label(name, price_cents, discount_percent=0):
    """Return the text of the shelf label of a product."""
    if discount_percent:
        if discount_percent >= 100:
            text = name + " - FREE"
        else:
            new_price = price_cents - price_cents * discount_percent // 100
            if new_price < 100:
                text = name + " - " + str(new_price) + "c (was " + str(price_cents) + "c)"
            else:
                text = name + " - $" + str(new_price // 100) + "." + str(new_price % 100).zfill(2) + " (was $" + str(price_cents // 100) + "." + str(price_cents % 100).zfill(2) + ")"
    else:
        if price_cents < 100:
            text = name + " - " + str(price_cents) + "c"
        else:
            text = name + " - $" + str(price_cents // 100) + "." + str(price_cents % 100).zfill(2)
    if len(text) > 32:
        text = text[:31] + "~"
    return text
FIX_EOF
fixture_commit "add the shelf labels"
