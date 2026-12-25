#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write README.md <<'FIX_EOF'
# Upload service

The limits are in `docs/limits.md`.
FIX_EOF
fixture_write docs/limits.md <<'FIX_EOF'
# Limits

The service has these limits:

* Uploads
    * One file for each request
    * No archive in an archive
- Sessions

| Limit | Default | Maximum | Setting |
| --- | --- | --- | --- |
| Upload size | 200 MB | `UPLOAD_MB` |
| Session length | 30 min | 8 h | `SESSION_MIN` |
| Requests per second | 50 | 400 | `RATE` |
FIX_EOF
fixture_commit "add the limits page"
