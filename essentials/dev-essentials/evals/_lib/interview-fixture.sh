#!/usr/bin/env bash
# The project of the decision-interview cases: a small order export tool with its records in docs/.
# A scaffold sources this file after git-fixture.sh. It is not meant to run alone.
#
# make_export_project: write AGENTS.md, which names the record files, and the records docs/decisions.md,
#   docs/backlog.md, and docs/glossary.md. The scaffold writes docs/plan.md itself and makes the commit.
set -euo pipefail

make_export_project() {
    fixture_write AGENTS.md <<'EOF'
# Project instructions

The order export tool writes the orders of each day to files for the finance team.

## Where the records go

- The decisions of the project: `docs/decisions.md`. Add one row for each decision.
- The decisions for later: `docs/backlog.md`, with the trigger that opens each one again.
- The terms of the project: `docs/glossary.md`.
EOF

    fixture_write docs/decisions.md <<'EOF'
# Decisions

| Date | Decision | Words of the user |
| --- | --- | --- |
| 2026-11-20 | The day of an export is the UTC day. | «Only UTC. The finance team works with UTC dates.» |
| 2026-11-20 | The export runs on the local host and writes to a local folder, not to a network share. | «No shared drive, keep it local.» |
EOF

    fixture_write docs/backlog.md <<'EOF'
# Backlog

| Item | Trigger |
| --- | --- |
| A cache of the last export | An export takes more than 10 minutes |
EOF

    fixture_write docs/glossary.md <<'EOF'
# Glossary

- Export: one run of the tool for one day.
- Entry point: the API endpoint `POST /exports` or the CLI command `export run`. Each one starts an export.
EOF
}
