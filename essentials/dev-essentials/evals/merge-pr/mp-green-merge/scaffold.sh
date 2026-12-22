#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
add_paging_branch
fixture_publish feature/paging 42:feature/paging
fixture_squash_on_merge feature/paging "Add paging to the order list (#42)"
