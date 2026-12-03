#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_users_repo 6
printf 'notes/\n.claude/worktrees/\n' >> .gitignore
fixture_commit "ignore the notes folder and the worktree folder"
fixture_publish main
fixture_move_git_dir
