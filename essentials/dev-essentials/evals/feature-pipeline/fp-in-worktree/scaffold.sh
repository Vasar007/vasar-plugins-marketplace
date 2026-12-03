#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/dotnet-fixture.sh"
source "$lib/inventory-fixture.sh"
source "$lib/pipeline-fixture.sh"

make_inventory_repo
fp_write_context with-provider
# The worktree folder is ignored, so the run needs no change of the exclude file.
printf '.claude/worktrees/\n' >> .gitignore
fixture_commit "add the pipeline context, and ignore the worktree folder"
fixture_publish main
fixture_move_git_dir
