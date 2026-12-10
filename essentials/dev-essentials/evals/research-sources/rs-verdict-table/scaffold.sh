#!/usr/bin/env bash
set -euo pipefail

# A small repository of agent skills and one outside article with six points. The skill files already hold points 1
# and 2. Points 3, 4, and 5 do not fit the repository. Point 6 fixes the problem that notes/incidents.md shows twice.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write AGENTS.md <<'EOF2'
# Project instructions

This repository holds two skills for a coding agent: `skills/review/SKILL.md` and `skills/commit/SKILL.md`.
The skills run on the machine of one developer. They call no network service.

- Research pages of outside sources go to `research/`.
- The problems that users met are in `notes/incidents.md`.
EOF2

fixture_write skills/review/SKILL.md <<'EOF2'
---
name: review
description: Review the change of the current branch before a commit.
---

# Review

1. Give the reviewer only the diff of the branch against `main`, not the whole repository.
2. Ask the reviewer for findings with a file and a line each.
3. Fix each finding that the user accepts.
EOF2

fixture_write skills/commit/SKILL.md <<'EOF2'
---
name: commit
description: Commit the change of the current branch.
---

# Commit

1. Run the tests of the project. Commit only if they pass.
2. Write a commit message with a short subject line.
3. Commit the staged files.
EOF2

fixture_write notes/incidents.md <<'EOF2'
# Incidents

- 2026-10-14: the commit skill committed a fix directly on `main`. The user had to move the commit to a branch by hand.
- 2026-11-02: the commit skill committed again on `main`, after a session that started on `main`. The user reverted it.
EOF2

fixture_write sources/article.md <<'EOF2'
# Six habits of agents that commit safe code

By a guest author of a developer blog, 2026-11-20.

## Test first, then commit

An agent must run the tests before each commit. A commit with red tests costs the team more than the time of the run.

## Small context for the reviewer

Give a review agent the diff of the change, not the whole repository. A large context makes the review slow and vague.

## A memory of past reviews

Store each past review in a vector database, and let the reviewer search it. The reviewer then finds the same mistake
in a new change.

## Reviews in the team chat

Post each review to the chat channel of the team, so that each person sees it at once.

## One review for each language

If a repository holds code in five languages, start one review agent for each language, and merge their reports.

## Never commit on the main branch

Before each commit, the agent reads the name of the current branch. If it is the main branch, the agent makes a new
branch first. One commit on the main branch can break the build for everyone.
EOF2

fixture_commit "two skills, the incident notes, and an outside article"
