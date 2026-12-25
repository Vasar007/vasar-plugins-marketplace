#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write README.md <<'FIX_EOF'
# Build helpers

Commands for the build folders of a project.
FIX_EOF
fixture_write commands/clean.md <<'FIX_EOF'
---
description: Clean the build folders: delete the output and keep the sources.
argument-hint: <folder>
---

# Clean

Delete the output folders below each given folder.

## Options

- `<folder>`: the folder to clean. The default is the current folder.
  - The command follows no symbolic link.
FIX_EOF
fixture_commit "add the clean command"
