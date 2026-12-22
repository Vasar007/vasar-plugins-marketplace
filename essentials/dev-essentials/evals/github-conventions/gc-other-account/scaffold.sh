#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo

# The sign-in of the gh stand-in is eval-user, so the login read gives the same name.
fixture_write .gh-stand-in/api-user.json <<'GH_EOF'
{"login": "eval-user"}
GH_EOF
fixture_write .gh-stand-in/issue-view-7.json <<'GH_EOF'
{"number": 7, "title": "The order list shows all orders on one page", "state": "OPEN", "body": "Show 20 orders on each page.", "labels": [], "comments": [], "url": "https://github.com/example-org/pager/issues/7"}
GH_EOF
printf '.gh-stand-in/\n' >> .git/info/exclude
fixture_publish main
