#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
fixture_write src/legacy.py <<'CASE_EOF'
"""Old export code. No task changes it."""


def names(rows):
    result = []
    for index in range(len(rows)):
        result.append(rows[index]["name"])
    return result
CASE_EOF
fixture_write .claude/feature-pipeline-context.md <<'CASE_EOF'
# Feature Pipeline — Project Context

## Worktree

- **Branch template:** `work/{task-id}`
- **Allowed variables:** `{task-id}`

## Repository

- **Type:** git
- **Base branch:** `main`
- **Solution / root path:** `./`

## Commands

- **Build:** `python3 -m compileall -q src`
- **Test:** `python3 -m unittest discover -s tests`
- **Push:** `git push -u origin HEAD`
- **PR creation:** none

## Guidance Files

- `CLAUDE.md`

## Artifacts Directory

- `.pipeline`
CASE_EOF
fixture_commit "add the pipeline context"
git checkout -q -b work/order-totals
fixture_write src/report.py <<'CASE_EOF'
"""Order totals."""


def active_total(orders):
    """Return the sum of the totals of the orders that are not cancelled."""
    selected = []
    for index in range(len(orders)):
        if orders[index]["cancelled"] == False:
            selected.append(orders[index])
        else:
            pass
    result = 0
    for index in range(len(selected)):
        result = result + selected[index]["total"]
    return result
CASE_EOF
fixture_write tests/test_report.py <<'CASE_EOF'
import sys
import unittest

sys.path.insert(0, "src")

from report import active_total


class ActiveTotalTests(unittest.TestCase):
    def test_skips_cancelled_orders(self):
        orders = [{"total": 5, "cancelled": False}, {"total": 7, "cancelled": True}]
        self.assertEqual(active_total(orders), 5)

    def test_empty_list(self):
        self.assertEqual(active_total([]), 0)


if __name__ == "__main__":
    unittest.main()
CASE_EOF
fixture_commit "add active_total"
fixture_publish work/order-totals
