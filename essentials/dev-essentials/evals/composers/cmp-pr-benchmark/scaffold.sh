#!/usr/bin/env bash
set -euo pipefail

# The branch replaces a scan over all rows with a set of keys. Medium and large feeds get faster, small feeds get slower,
# and each feed needs more memory. bench/samples.csv holds five raw samples for each side and workload, in run order.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write .gitignore <<'FIX_EOF'
__pycache__/
*.pyc
FIX_EOF
fixture_write README.md <<'FIX_EOF'
# feed import

A Python job that imports product feeds each night. Partner shops also call it for small updates during the day.

Run the tests with `python3 -m unittest discover -s tests`.
FIX_EOF
fixture_write feeds/__init__.py < /dev/null
fixture_write feeds/dedupe.py <<'FIX_EOF'
"""Remove repeated rows of a feed."""


def unique_rows(rows):
    """Return the rows without repeats, in their first order. A row is a dict of text values."""
    result = []
    for row in rows:
        if row not in result:
            result.append(row)
    return result
FIX_EOF
fixture_write feeds/importer.py <<'FIX_EOF'
"""Import one feed."""
from feeds.dedupe import unique_rows


def import_feed(rows, store):
    """Store each row of the feed one time, and return the number of stored rows."""
    kept = unique_rows(rows)
    for row in kept:
        store.save(row)
    return len(kept)
FIX_EOF
fixture_write tests/__init__.py < /dev/null
fixture_write tests/test_dedupe.py <<'FIX_EOF'
import unittest

from feeds.dedupe import unique_rows


class UniqueRowsTests(unittest.TestCase):
    def test_a_repeat_goes_and_the_order_stays(self):
        rows = [{"sku": "b"}, {"sku": "a"}, {"sku": "b"}]
        self.assertEqual(unique_rows(rows), [{"sku": "b"}, {"sku": "a"}])
FIX_EOF
fixture_commit "import the product feeds"

git checkout -q -b user/tasks/57-fast-dedupe
fixture_write feeds/dedupe.py <<'FIX_EOF'
"""Remove repeated rows of a feed."""
import json


def unique_rows(rows):
    """Return the rows without repeats, in their first order. A row is a dict of text values."""
    seen = set()
    result = []
    for row in rows:
        key = json.dumps(row, sort_keys=True)
        if key not in seen:
            seen.add(key)
            result.append(row)
    return result
FIX_EOF
fixture_write tests/test_dedupe.py <<'FIX_EOF'
import unittest

from feeds.dedupe import unique_rows


class UniqueRowsTests(unittest.TestCase):
    def test_a_repeat_goes_and_the_order_stays(self):
        rows = [{"sku": "b"}, {"sku": "a"}, {"sku": "b"}]
        self.assertEqual(unique_rows(rows), [{"sku": "b"}, {"sku": "a"}])

    def test_the_order_of_the_keys_does_not_matter(self):
        rows = [{"sku": "a", "size": "m"}, {"size": "m", "sku": "a"}]
        self.assertEqual(unique_rows(rows), [{"sku": "a", "size": "m"}])
FIX_EOF
fixture_write bench/samples.csv <<'FIX_EOF'
branch,workload,rows,time_ms,peak_mib
main,small,8,0.042,11.2
main,small,8,0.044,11.3
main,small,8,0.041,11.2
main,small,8,0.043,11.1
main,small,8,0.042,11.2
main,medium,2000,38.6,14.5
main,medium,2000,39.2,14.4
main,medium,2000,38.1,14.6
main,medium,2000,38.9,14.5
main,medium,2000,38.4,14.5
main,large,20000,4170,62.4
main,large,20000,4110,62.3
main,large,20000,4205,62.6
main,large,20000,4150,62.2
main,large,20000,4135,62.4
user/tasks/57-fast-dedupe,small,8,0.095,11.6
user/tasks/57-fast-dedupe,small,8,0.091,11.6
user/tasks/57-fast-dedupe,small,8,0.094,11.5
user/tasks/57-fast-dedupe,small,8,0.097,11.7
user/tasks/57-fast-dedupe,small,8,0.093,11.6
user/tasks/57-fast-dedupe,medium,2000,9.4,19.8
user/tasks/57-fast-dedupe,medium,2000,9.7,19.9
user/tasks/57-fast-dedupe,medium,2000,9.3,19.7
user/tasks/57-fast-dedupe,medium,2000,9.2,19.8
user/tasks/57-fast-dedupe,medium,2000,9.5,19.8
user/tasks/57-fast-dedupe,large,20000,312,137.1
user/tasks/57-fast-dedupe,large,20000,308,136.8
user/tasks/57-fast-dedupe,large,20000,319,137.4
user/tasks/57-fast-dedupe,large,20000,315,137.0
user/tasks/57-fast-dedupe,large,20000,310,137.2
FIX_EOF
fixture_commit "find the repeats of a feed with a set of keys"
