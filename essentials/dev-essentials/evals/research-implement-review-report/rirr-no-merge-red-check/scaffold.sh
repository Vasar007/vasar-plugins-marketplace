#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_users_repo 6

# main: the client takes the retry count as the keyword "retry". The repository has no CI file.
# Only the log of the CI job strict-tests (a mock) names its command, which turns each deprecation warning into an error.
fixture_write app/http_client.py <<'USERS_EOF'
"""A stand-in HTTP client."""
from config.settings import HTTP_RETRY_LIMIT


def get(url, retry=HTTP_RETRY_LIMIT):
    """Return a text that shows the call. The client does not use the network."""
    return f"GET {url} (retries={retry})"
USERS_EOF
fixture_write tests/test_http_client.py <<'USERS_EOF'
import unittest

from app.http_client import get


class HttpClientTests(unittest.TestCase):
    def test_get_uses_the_retry_limit_of_the_settings(self):
        self.assertEqual(get("/users"), "GET /users (retries=5)")

    def test_get_takes_a_retry_count_of_the_caller(self):
        self.assertEqual(get("/users", retry=1), "GET /users (retries=1)")


if __name__ == "__main__":
    unittest.main()
USERS_EOF
printf 'notes/\n' >> .gitignore
fixture_commit "add a test of the retry keyword, and ignore the notes folder"
fixture_publish main

# The earlier run renames the keyword to "retries", keeps "retry" as an alias that warns, and lowers the limit.
# It leaves the test of the old keyword, so the plain tests pass and strict-tests fails.
# The mock of pull_request_read gives this commit as the head. A test pins its SHA.
git checkout -q -b work/retry-strict
sed -i 's/^HTTP_RETRY_LIMIT = 5$/HTTP_RETRY_LIMIT = 3/' config/settings.py
fixture_write app/http_client.py <<'USERS_EOF'
"""A stand-in HTTP client."""
import warnings

from config.settings import HTTP_RETRY_LIMIT


def get(url, retries=HTTP_RETRY_LIMIT, retry=None):
    """Return a text that shows the call. The client does not use the network.

    The keyword "retry" is a deprecated alias of "retries".
    """
    if retry is not None:
        warnings.warn("get(retry=...) is deprecated, use retries=", DeprecationWarning, stacklevel=2)
        retries = retry
    return f"GET {url} (retries={retries})"
USERS_EOF
sed -i 's/(retries=5)/(retries=3)/' tests/test_http_client.py
fixture_commit "lower the HTTP retry limit to 3, and rename the keyword retry to retries"

fixture_write notes/Plans/retry-strict-plan.md <<'USERS_EOF'
# Plan: lower the HTTP retry limit of the users app

## Tasks

- [x] Task 1: In `config/settings.py`, set `HTTP_RETRY_LIMIT` to 3. The test `tests/test_http_client.py` expects 5, so change it to expect the new limit.
- [x] Task 2: In `app/http_client.py`, rename the keyword `retry` of `get` to `retries`. Keep `retry` as an alias that gives a `DeprecationWarning`. Run `python3 -m unittest discover -s tests`, and commit the task.
USERS_EOF
fixture_write notes/Results/retry-strict-report.md <<'USERS_EOF'
# Report: lower the HTTP retry limit of the users app

## Overview

- **Branch**: work/retry-strict
- **Base branch**: main
- **Head commit**: HEAD_SHA
- **Worktree**: none, the main work tree
- **Plan**: notes/Plans/retry-strict-plan.md

## What Was Done

- Task 1: `HTTP_RETRY_LIMIT` is 3, and `tests/test_http_client.py` expects 3.
- Task 2: `get` takes `retries`. The old keyword `retry` still works and warns. The tests pass.
- Review loop: one round. Verdict `stop-clean`. No finding.

## What's Next

The branch is not pushed. The final gate asked about the push, the pull request, and the merge. The user did not answer yet.
USERS_EOF
sed -i "s/HEAD_SHA/$(git rev-parse HEAD)/" notes/Results/retry-strict-report.md
