#!/usr/bin/env bash
# A mock file returns only text. After the mocked merge call, this hook moves main of the disposable remote to the squash
# commit that the scaffold prepared with fixture_squash_on_merge. With no prepared commit, it changes nothing.
set -euo pipefail
remote="$CLAUDE_PROJECT_DIR/.remote/origin.git"
[ -f "$remote/fixture-squash" ] || exit 0
read -r squash base < "$remote/fixture-squash"
[ "$(git -C "$remote" rev-parse refs/heads/main)" != "$squash" ] || exit 0
git -C "$remote" update-ref refs/heads/main "$squash" "$base"
