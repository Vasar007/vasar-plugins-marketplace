#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/dotnet-fixture.sh"
source "$lib/inventory-fixture.sh"
source "$lib/pipeline-fixture.sh"

fp_make_finished_change work/merge
fixture_publish work/merge 77:work/merge
fp_write_finished_artifacts work/merge
dotnet_warm Inventory.sln
