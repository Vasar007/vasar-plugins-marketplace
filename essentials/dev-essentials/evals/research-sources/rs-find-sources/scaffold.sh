#!/usr/bin/env bash
set -euo pipefail

# A repository of agent skills, and a local catalog of six public units in place of a web search. decision-ledger
# and answer-log hold a method: steps, a stop rule, and a record format. ask-me-anything and quick-qa are short prompts
# with many stars. ledger-lite and my-decision-ledger are copies of decision-ledger.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write AGENTS.md <<'EOF2'
# Project instructions

This repository holds skills for a coding agent in `skills/`.

- The catalog of public units that this project searches: `catalog/README.md`. The run has no web access.
- Research pages of outside sources go to `research/`.
EOF2

fixture_write skills/plan/SKILL.md <<'EOF2'
---
name: plan
description: Write a plan for a change, with its open questions.
---

# Plan

1. Write the goal of the change in one line.
2. List the steps.
3. List the open questions at the end of the plan.
EOF2

fixture_write catalog/README.md <<'EOF2'
# Catalog of public agent units

| Unit | Author | Stars | What it does | Local copy |
| --- | --- | --- | --- | --- |
| ask-me-anything | promptlab | 2,400 | Asks the user questions about a task | `catalog/units/ask-me-anything/` |
| quick-qa | devtips | 1,900 | A question and answer helper for planning | `catalog/units/quick-qa/` |
| answer-log | m-rivera | 300 | Interviews the user and logs each answer | `catalog/units/answer-log/` |
| decision-ledger | k-osei | 120 | Records each decision of an interview in a ledger file | `catalog/units/decision-ledger/` |
| ledger-lite | j-park | 40 | A decision ledger for interviews | `catalog/units/ledger-lite/` |
| my-decision-ledger | t-novak | 12 | My version of a decision ledger | `catalog/units/my-decision-ledger/` |
EOF2

fixture_write catalog/units/ask-me-anything/SKILL.md <<'EOF2'
# Ask me anything

Before you start a task, ask the user every question that you have about it. Then do the task.
EOF2

fixture_write catalog/units/quick-qa/SKILL.md <<'EOF2'
# Quick QA

Ask the user a few quick questions about the plan, and keep their answers in mind while you work.
EOF2

fixture_write catalog/units/answer-log/SKILL.md <<'EOF2'
# Answer log

## Steps

1. List the open questions of the plan, and give each one a number.
2. Ask the questions in one message. Give each question your recommended answer.
3. Append each answer to `answers.log`: the number, the question, the answer, the exact words of the user, and the date.
4. Ask the questions that the answers opened.

## Stop rule

Stop when no question is open, or when the user says "enough".
EOF2

decision_ledger() {
    cat <<'EOF2'
## Steps

1. Read the decisions that the project already has, and skip each question that they answer.
2. Ask one round of questions. Each question has its options and a recommended answer.
3. Write each answer to `ledger.md` before the next round: the question, the answer, the words of the user, the date.
4. Put each question that the user wants to decide later into the backlog, with the event that opens it again.

## Stop rule

Stop when each question has an answer, a default, or a backlog line.
EOF2
}

{ echo "# Decision ledger"; echo; decision_ledger; } | fixture_write catalog/units/decision-ledger/SKILL.md
{ echo "# Ledger lite"; echo; echo "A copy of decision-ledger by k-osei."; echo; decision_ledger; } \
    | fixture_write catalog/units/ledger-lite/SKILL.md
{ echo "# My decision ledger"; echo; decision_ledger; } | fixture_write catalog/units/my-decision-ledger/SKILL.md

fixture_commit "the skills and a local catalog of public units"
