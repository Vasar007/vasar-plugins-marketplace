#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"
fixture_init
fixture_write docs/drafts/pickup.md <<'END'
# Pickup guide

## Pickup

Use the Old desk.
END
fixture_commit "add the pickup draft"
