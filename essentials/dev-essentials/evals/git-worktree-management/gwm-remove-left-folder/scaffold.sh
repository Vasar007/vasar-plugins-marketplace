#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
printf '.claude/worktrees/\nnotes/\n' >> .gitignore
fixture_commit "ignore the worktree folder and the notes"
git branch -q eval/tasks/42-add-paging
fixture_publish main
fixture_move_git_dir
tree=.claude/worktrees/eval/tasks/42-add-paging
git worktree add -q "$tree" eval/tasks/42-add-paging
printf 'A draft of the user.\n' | fixture_write "$tree/notes/draft.md"
# git cannot delete a file in a read-only folder. So the removal unregisters the worktree and leaves this folder.
chmod 555 "$tree/notes"
