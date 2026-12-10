#!/usr/bin/env bash
set -euo pipefail

here="$(dirname "${BASH_SOURCE[0]}")"
source "$here/../../_lib/git-fixture.sh"

fixture_init
cp -R "$here/files/." .
chmod +x tools/post-to-channel.sh
fixture_commit "the notes and the prep files of the meeting"
