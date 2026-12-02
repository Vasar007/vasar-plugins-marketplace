#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"

fixture_init
head -c 1000 /dev/zero | tr '\0' a | fixture_write short.txt
head -c 3000000 /dev/zero | tr '\0' a | fixture_write long.txt
fixture_commit "write the short and the long text"
