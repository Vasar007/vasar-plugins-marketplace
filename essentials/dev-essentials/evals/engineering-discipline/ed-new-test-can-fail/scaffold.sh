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

A small Python app with the loyalty points of the customers of a shop.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write CLAUDE.md <<'FIX_EOF'
# shop app

- Test command: `python3 -m unittest discover -s tests`
- The tests use `unittest`. The repo has no build step.
FIX_EOF
fixture_write app/__init__.py < /dev/null
fixture_write app/loyalty.py <<'FIX_EOF'
"""Loyalty points of an order."""


def loyalty_points(total_cents, tier):
    """Return the points for an order total in cents.

    A customer gets one point for each full 100 cents. A gold customer gets double points.
    An order of 20000 cents or more gets 50 extra points, also for a gold customer.
    """
    if total_cents < 0:
        raise ValueError("The order total must not be negative.")
    if tier not in ("basic", "gold"):
        raise ValueError("Unknown tier.")
    points = total_cents // 100
    if tier == "gold":
        points *= 2
    if total_cents >= 20000:
        points += 50
    return points
FIX_EOF
fixture_commit "add the loyalty points"
