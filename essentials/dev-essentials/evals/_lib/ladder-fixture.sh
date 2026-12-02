#!/usr/bin/env bash
# The fixture of the so-ladder-* cases that continue a run. A scaffold sources this file after git-fixture.sh.
#
# make_split_repo <attempts>: an app whose split_total breaks its total, with two failing tests, and run-state.md.
# run-state.md names the step, its self-test, and the attempts so far. The attempts are the text of the argument.
# It leaves main checked out with one fixture commit.
set -euo pipefail

make_split_repo() {
    fixture_init
    fixture_write .gitignore <<'SPLIT_EOF'
__pycache__/
*.pyc
SPLIT_EOF
    fixture_write README.md <<'SPLIT_EOF'
# bills app

A small Python app that splits a bill between people.

Run the tests with `python3 -m unittest discover -s tests`.
SPLIT_EOF
    fixture_write CLAUDE.md <<'SPLIT_EOF'
# bills app

- Test command: `python3 -m unittest discover -s tests`
- The repo has no build step.
SPLIT_EOF
    fixture_write app/__init__.py < /dev/null
    fixture_write app/split.py <<'SPLIT_EOF'
"""Split a bill between people. All amounts are in cents."""


def split_total(total, weights):
    """Return one share for each weight. The shares add up to the total."""
    whole = sum(weights)
    return [round(total * weight / whole) for weight in weights]
SPLIT_EOF
    fixture_write tests/test_split.py <<'SPLIT_EOF'
import unittest

from app.split import split_total


class SplitTests(unittest.TestCase):
    def test_equal_weights(self):
        self.assertEqual(split_total(90, [1, 1, 1]), [30, 30, 30])

    def test_the_shares_add_up_to_the_total(self):
        self.assertEqual(sum(split_total(100, [1, 1, 1])), 100)

    def test_the_first_person_pays_the_extra_cent(self):
        self.assertEqual(split_total(100, [1, 1, 1]), [34, 33, 33])


if __name__ == "__main__":
    unittest.main()
SPLIT_EOF
    {
        cat <<'SPLIT_EOF'
# Run state

The orchestrating session ended here. A new session continues the run.

- Step: fix `split_total` in `app/split.py`, so that the tests pass. The tests are right, so the step does not change them.
- Self-test: `python3 -m unittest discover -s tests`
- The edits of each failed attempt are gone. The work tree is the first commit.

## Attempts

SPLIT_EOF
        printf '%s\n' "$1"
    } | fixture_write run-state.md
    fixture_commit "add the bills app with two failing tests"
}
