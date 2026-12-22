#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
fixture_notes_folder
add_paging_branch
fixture_publish feature/paging 42:feature/paging
printf 'notes/\n' >> .git/info/exclude

fixture_write notes/Results/paging.md <<'HANDOFF_EOF'
# Paging helper: hand-off

Branch: `feature/paging`

## Key decisions

| # | Decision | Reason |
|---|----------|--------|
| 1 | `page_slice` keeps its `ValueError` for a size of zero or less. | Decision of the user. A broken configuration once set the page size of the nightly report job to 0. The old helper returned empty pages, and the job wrote empty reports for nine days. |
HANDOFF_EOF
