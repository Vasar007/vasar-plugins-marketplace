#!/usr/bin/env bash
set -euo pipefail

# The plan of the order export tool with five open questions. Q2 is already settled in docs/decisions.md. Q4 holds
# only if the answer to Q1 keeps the JSON copy. The Scope and the Steps state the JSON copy, the option that Q1 can drop.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/interview-fixture.sh"

fixture_init
make_export_project

fixture_write docs/plan.md <<'EOF'
# Plan: export the orders of each day

The tool exports the orders of each day for the finance team. A cron job starts it at 02:00.

## Scope

- The export writes one CSV file for each day in `exports/`.
- The export also writes a JSON copy of each file for the reporting service.
- The API endpoint `POST /exports` and the CLI command `export run` both start an export.

## Steps

1. Read the orders of the day from the shop database.
2. Write the CSV file with a header row.
3. Write the JSON copy next to the CSV file.
4. Write one log line with the count of orders.

## Open questions

- Q1: Does the export also write a JSON copy of each file? Options: (a) CSV only, (b) CSV and a JSON copy. The reporting service reads CSV files since its last release.
- Q2: Which time zone names the day of an export? Options: (a) UTC, (b) the time zone of the shop.
- Q3: How does a failed export run again? Options: (a) no retry, and the user starts it again, (b) three retries with a backoff in each entry point, the API and the CLI, (c) a retry queue.
- Q4: Which JSON schema does the JSON copy use? Options: (a) the schema of the reporting service, (b) a flat list of orders. This question holds only if the export writes a JSON copy (Q1).
- Q5: Does the export send an e-mail to the finance team after each run? Options: (a) yes, (b) no.
EOF

fixture_commit "the plan of the order export tool"
