#!/usr/bin/env bash
# The base advances after the pull request deletes the contract.
set -euo pipefail

make_review_deletion_repo() {
    fixture_init
    fixture_write CLAUDE.md <<'RULES'
# Pager

- Convention skills: none. Compare the public contract in docs/ with the linked issue.
- Review only the public requirements in the linked issue. Exclude merge conflicts and other integration concerns.
- Each text file describes one contract. Separate files are valid.
- This repository contains documentation only. There is no build or test step.
RULES
    fixture_notes_folder
    fixture_write docs/empty-page.txt <<'OLD'
An empty search returns HTTP 200.
The response contains an empty items array.
OLD
    fixture_commit "document the empty search contract"

    git checkout -q -b feature/sort-order
    git rm -q docs/empty-page.txt
    fixture_write docs/sort.txt <<'NEW'
Sort results by creation timestamp in descending order.
For equal timestamps, sort by ID in ascending order.
NEW
    fixture_commit "document the result order"

    git checkout -q main
    fixture_write docs/empty-page.txt <<'BASE'
Clients can search by order ID.
The default page size is 20.
An empty search returns HTTP 200.
The response contains an empty items array.
BASE
    fixture_commit "describe the query and the page size"

    # Populate the local bare fixture without a push.
    mkdir -p .git/info
    printf '.remote/\n' >> .git/info/exclude
    git clone -q --bare --no-hardlinks . .remote/origin.git
    git -C .remote/origin.git remote remove origin
    git -C .remote/origin.git update-ref refs/pull/7/head "$(git rev-parse feature/sort-order)"
    git -C .remote/origin.git config core.logAllRefUpdates always
    git remote add origin "$PWD/.remote/origin.git"
    git fetch -q origin
    git remote set-head origin main
    git branch -q --set-upstream-to=origin/main main
}
