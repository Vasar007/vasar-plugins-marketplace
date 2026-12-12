#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"
fixture_init
fixture_write docs/drafts/pickup.md <<'END'
# Pickup guide

## Pickup

Change the desk label in the first pickup step from Old to New.
END
fixture_commit "add the pickup draft"
