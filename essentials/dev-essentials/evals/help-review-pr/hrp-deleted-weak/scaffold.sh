#!/usr/bin/env bash
set -euo pipefail

[[ -z "$(ls -A)" ]] || { echo "Use an empty workspace." >&2; exit 1; }
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/review-deletion-fixture.sh"

make_review_deletion_repo
