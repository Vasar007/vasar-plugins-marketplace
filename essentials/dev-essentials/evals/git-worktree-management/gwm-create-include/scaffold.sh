#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
# The repository ignores the worktree folder and the local files. .worktreeinclude names the files of a new worktree.
printf '.claude/worktrees/\nlocal.env\n*.cache\n' >> .gitignore
printf 'local.env\ndraft.txt\n' | fixture_write .worktreeinclude
fixture_commit "ignore the worktree folder and the local files, and name the files of a new worktree"
fixture_publish main
fixture_move_git_dir
# Files of the user that git does not track. Only local.env is ignored and named in .worktreeinclude.
printf 'PAGER_DB=local.sqlite\n' | fixture_write local.env
printf 'A draft of the user.\n' | fixture_write draft.txt
printf 'cached pages\n' | fixture_write build.cache
