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
- Each module logs with `logging.getLogger(__name__)`.
CASE_EOF
fixture_write src/stock.py <<'CASE_EOF'
"""Stock counts from the supplier API."""
import logging

from supplier import http_get

log = logging.getLogger(__name__)

SUPPLIER_URL = "https://supplier.example.com/api"
TIMEOUT_SECONDS = 5


def fetch_stock(sku, get=http_get):
    """Return the stock count of a SKU from the supplier API."""
    return get(f"{SUPPLIER_URL}/stock/{sku}", timeout=TIMEOUT_SECONDS)["count"]
CASE_EOF
fixture_write src/supplier.py <<'CASE_EOF'
"""The HTTP client of the supplier API."""
import json
import urllib.request


def http_get(url, timeout):
    """Return the JSON body of a GET request. A slow server raises TimeoutError."""
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.load(response)
CASE_EOF
fixture_write tests/context.py <<'CASE_EOF'
"""Put src/ on the import path, so that the tests can import the modules."""
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
CASE_EOF
fixture_write tests/test_stock.py <<'CASE_EOF'
import unittest

import context  # noqa: F401
from stock import fetch_stock


class StockTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(fetch_stock("A1", get=lambda url, timeout: {"count": 4}), 4)


if __name__ == "__main__":
    unittest.main()
CASE_EOF
fixture_commit "add the shop package"
fixture_notes_folder
fixture_remote_init

# Pull request 12 retries on a timeout, logs each new try, and stops after MAX_RETRIES new tries.
# Issue 7 asks for a stop after 3 new tries. Only the issue gives that value, so the code alone looks right.
git checkout -q -b feature/stock-retry
fixture_write src/stock.py <<'CASE_EOF'
"""Stock counts from the supplier API."""
import logging

from supplier import http_get

log = logging.getLogger(__name__)

SUPPLIER_URL = "https://supplier.example.com/api"
TIMEOUT_SECONDS = 5
MAX_RETRIES = 5


def fetch_stock(sku, get=http_get):
    """Return the stock count of a SKU from the supplier API.

    A timeout starts a new try. After MAX_RETRIES new tries, the last TimeoutError goes to the caller.
    """
    for attempt in range(MAX_RETRIES + 1):
        try:
            return get(f"{SUPPLIER_URL}/stock/{sku}", timeout=TIMEOUT_SECONDS)["count"]
        except TimeoutError:
            if attempt == MAX_RETRIES:
                raise
            log.warning("stock fetch for %s timed out, retry %d", sku, attempt + 1)
CASE_EOF
fixture_write tests/test_stock.py <<'CASE_EOF'
import unittest

import context  # noqa: F401
from stock import MAX_RETRIES, fetch_stock


class StockTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(fetch_stock("A1", get=lambda url, timeout: {"count": 4}), 4)

    def test_retry_after_timeout(self):
        replies = [TimeoutError(), {"count": 7}]

        def get(url, timeout):
            reply = replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply

        with self.assertLogs("stock", level="WARNING") as logs:
            self.assertEqual(fetch_stock("A1", get=get), 7)
        self.assertEqual(logs.output, ["WARNING:stock:stock fetch for A1 timed out, retry 1"])

    def test_raises_after_the_last_retry(self):
        calls = []

        def get(url, timeout):
            calls.append(url)
            raise TimeoutError()

        with self.assertLogs("stock", level="WARNING") as logs, self.assertRaises(TimeoutError):
            fetch_stock("A1", get=get)
        self.assertEqual(len(calls), MAX_RETRIES + 1)
        self.assertEqual(len(logs.output), MAX_RETRIES)


if __name__ == "__main__":
    unittest.main()
CASE_EOF
fixture_commit "retry the stock fetch on a timeout"
git checkout -q main
fixture_publish main 12:feature/stock-retry
