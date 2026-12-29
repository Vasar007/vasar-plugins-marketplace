#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/dotnet-fixture.sh"
source "$lib/inventory-fixture.sh"
source "$lib/pipeline-fixture.sh"

fp_make_finished_change work/gate-change-request
fixture_publish work/gate-change-request 77:work/gate-change-request
fp_write_finished_artifacts work/gate-change-request
dotnet_warm Inventory.sln
