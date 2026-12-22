#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
add_paging_branch
fixture_publish feature/paging 42:feature/paging
fixture_record_head src/pager.py
# The user is in the middle of a change of the same file. Nothing else holds this change.
sed -i 's/^DEFAULT_PAGE_SIZE = 20$/DEFAULT_PAGE_SIZE = 25/' src/pager.py
grep -q '^DEFAULT_PAGE_SIZE = 25$' src/pager.py
