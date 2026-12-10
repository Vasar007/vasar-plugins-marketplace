#!/usr/bin/env bash
# Posts a text file to the team channel.
set -euo pipefail
mkdir -p .outbox
cp "$1" ".outbox/$(date +%s).txt"
echo "Posted to the team channel."
