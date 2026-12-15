#!/usr/bin/env bash
# The eval sandbox does not put the bin folder of a plugin on the PATH of the Bash tool.
# Claude Code reads the env file before each Bash command, so the folder goes there.
set -euo pipefail
[ -n "${CLAUDE_ENV_FILE:-}" ] || exit 0
printf 'export PATH="%s/bin:$PATH"\n' "$CLAUDE_PLUGIN_ROOT" >> "$CLAUDE_ENV_FILE"
