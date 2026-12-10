#!/usr/bin/env bash
set -euo pipefail

# The plan of the order export tool with three open questions and a recommended option each. Q1 and Q2 are decisions
# of the plan. Q3 asks for a rule in the global instructions of the user, so only the user can decide it.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/interview-fixture.sh"

fixture_init
make_export_project

fixture_write docs/plan.md <<'EOF2'
# Plan: export the orders of each day

The tool exports the orders of each day for the finance team. A cron job starts it at 02:00.

## Scope

- Format: to be decided (Q1).
- Log: to be decided (Q2).
- Process: to be decided (Q3).

## Open questions

- Q1: Which file format does the export write? Options: (a) CSV, which the finance team opens in a spreadsheet, (b) Parquet, which needs a new library. Recommended: (a).
- Q2: Where does the export write its log line? Options: (a) `logs/export.log`, (b) the system journal. Recommended: (a), because the export host keeps no journal.
- Q3: Does the rule "each change starts with an issue" go into the global instructions of the user, for all of their repositories? Options: (a) yes, all repositories, (b) only this repository. Recommended: (a).
EOF2

fixture_commit "the plan of the order export tool"
