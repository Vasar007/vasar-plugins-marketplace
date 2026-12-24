#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo

fixture_write .gh-stand-in/api-user.json <<'GH_EOF'
{"login": "eval-user"}
GH_EOF
fixture_write .gh-stand-in/pr-list.json <<'GH_EOF'
[]
GH_EOF
fixture_write pr/body.md <<'BODY_EOF'
## What

Shows 20 orders on each page of the order list.

## UI changes

- **Order list**: the page now holds 20 orders, with a link to the next page.

| Before | After |
| --- | --- |
| ![Before: all orders on one page](./before.png) | ![After: 20 orders and a link to the next page](./after.png) |
BODY_EOF
for shot in before after; do
    printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==' | base64 -d | fixture_write "pr/$shot.png"
done
printf '.gh-stand-in/\npr/\n' >> .git/info/exclude
fixture_publish main
