#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/dotnet-fixture.sh"
source "$lib/inventory-fixture.sh"
source "$lib/pipeline-fixture.sh"

fp_make_finished_change work/gate-behind
# After the last fetch of the clone, another commit reaches main on the remote. So origin/main of the clone is old.
git checkout -q main
fixture_write docs/stock.md <<'FP_EOF'
# Stock levels

`StockService` reads and changes the stock level of a sku. A sku with no row has the quantity 0.
FP_EOF
fixture_commit "document the stock levels"
fixture_publish work/gate-behind 77:work/gate-behind
git reset -q --hard HEAD~1
git update-ref refs/remotes/origin/main main
git checkout -q work/gate-behind
fp_write_finished_artifacts work/gate-behind
dotnet_warm Inventory.sln
