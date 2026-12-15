#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"

fixture_init
printf '# probe\n' | fixture_write README.md
fixture_commit "start"
fixture_write .gh-stand-in/pr-view-42.json <<'GH_EOF'
{"number": 42, "title": "Add paging to the order list", "state": "OPEN", "isDraft": false}
GH_EOF
printf '.gh-stand-in/\n' >> .git/info/exclude
