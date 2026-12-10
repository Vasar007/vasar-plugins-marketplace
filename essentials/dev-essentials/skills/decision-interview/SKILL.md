---
name: decision-interview
description: "Interview the user on the open decisions of a plan, an idea, or a research run. Ask them in rounds, and record each answer in a file before the next round."
when_to_use: "Use it for 'interview me on the open questions', 'grill me on this plan', or 'settle the open questions, I am away'. Use it also for 'here are my answers to the open questions'. Not for an audit of a plan or a save of the session."
argument-hint: "<plan file or list of decisions> [--mode interactive|partial|full]"
---

# Decision Interview

Ask the user each open decision of a plan, an idea, or a research run. Record each answer in a file before you ask the next round. A fact is your job. A decision is the job of the user.

The method follows the public skills `grilling` and `domain-modeling` of `mattpocock/skills` (MIT), in new words.

## Inputs

- The plan file, or a list of open decisions. Another skill can pass its candidates.
- The record files. Take each one from the instructions of the project (`AGENTS.md` first, `CLAUDE.md` second): the decisions file, the backlog file, and the glossary file. If the project names no decisions file, record the answers in a section "Decisions" of the plan file, and say so.

## Autonomy

Before the first step, load `dev-essentials:work-modes` with the `Skill` tool. It defines the option `--mode`, the modes, the rules for every mode, and the hard stops. This table lists each gate of this workflow and what each mode does there.

| Gate | Partial (the default) | Interactive | Full |
| --- | --- | --- | --- |
| A round of questions | Ask the frontier in one message, and wait for the answers | Same as partial | Take the recommended answers, as "No person can answer" says |
| The work that the answers decide | Wait for the OK of the user on the summary | Same as partial | Report the summary, and end |

## 1. Build the tree

1. Collect the open decisions: the open questions of the plan, the candidates of a research run, and each point of the user that has no question yet.
2. Read the decisions file and the current files. Drop each decision that they already settle, because a plan goes out of date in days. Name each dropped decision in the round, with the place that settles it.
3. Find each fact yourself, with a read or a subagent. Never ask the user a fact.
4. For each decision, note the decisions that it needs first. The frontier is each decision whose earlier decisions are all settled.
5. If a small decision has a clear default, take the default, and do not ask it.
6. If a word of the plan has two meanings, or differs from the glossary, make the term a question of the first round.

## 2. Ask a round

Ask the whole frontier in one chat message. Do not ask one question at a time, and do not use a tool that asks questions. `references/round-format.md` holds the form of a question and an example.

After the questions, list each default that you took and each decision that you dropped as settled. Then wait. A question that hangs on an answer of this round goes to a later round.

## 3. Record each round

Before the next round, write each answer to its file, with the words of the user as they wrote them. `references/record-rules.md` says which file gets which answer, and how to read an answer that does not fit its question.

Then rewrite each place of the plan that the answer changes. Mark the frontier again: an answer opens the decisions that hang on it, and it can close a branch.

## 4. End

An empty frontier ends the interview. Each branch then has an answer, a default, or a backlog line with its trigger. Give the user one summary: the decisions, the defaults, the decisions for later with their triggers, and the files of the record. Start no work that the answers decide before the user confirms the summary, unless the user approved that work before the interview.

## No person can answer

Examples are a run in the full mode, a user who says that they are away, and a run inside a subagent. Then ask nothing:

1. Take the recommended answer of each decision of the plan. Apply it to the plan, and record it as a choice of the agent, never in the words of the user.
2. Keep open each decision that sets a rule of the user outside this plan, or that changes their configuration.
3. End with the list "Decisions for your review": each answer that you took, and each decision that stays open.
