#!/usr/bin/env bash
set -euo pipefail
lib="$(dirname "$0")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/guide-fixture.sh"

make_guide
fixture_write jobs.md <<'FIX_EOF'
1. The nightly count prints the stock list independently of inspection or approval.
2. When a ticket opens, the desk receives an alert.
FIX_EOF
fixture_write june-05.csv <<'FIX_EOF'
time,returns,damaged
20:59,11,
FIX_EOF
fixture_commit "add the field desk page and notes"
