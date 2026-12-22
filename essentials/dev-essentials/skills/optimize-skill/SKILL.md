---
name: optimize-skill
description: >-
  Optimize one Claude Code skill for tokens and clarity, and keep its
  behavior. The run audits the skill, applies the plan in local commits, and
  makes sure that the skill still behaves the same. It never pushes.
when_to_use: >-
  Use it for "optimize this skill", "cut the tokens of this skill", or "audit
  this skill against the skill docs". Do not use it to review a code change.
  Use review-loop for that.
argument-hint: "<skill-folder|plugin:skill> [--report-dir=<path>] [--settled=<file>] [--auditor-model=<model>] [--applier-model=<model>] [--reviewer-model=<model>] [--review-fixer-model=<model>] [--mode interactive|partial|full]"
---

# Optimize skill

Make one skill shorter and clearer, and keep its results, gates, and contracts. Each line of the
target that restricts, repeats, or scripts the work must earn its place. If the target is a long
step script, plan a rewrite from its goal, facts, gates, output, and traps, not a line-by-line trim.
[references/audit-report-format.md](references/audit-report-format.md) has the criteria.

You are the orchestrator. You collect the facts, dispatch the agents, and decide the open items.

## Parameters

| Parameter | Default | Meaning |
| --- | --- | --- |
| first argument | none, ask | The target: a skill folder, or a `plugin:skill` name in the current repository |
| `--report-dir` | none, ask | The folder for the audit report and the review report. Git must not track it. |
| `--settled` | none | A file with more settled decisions for the Settled list |
| `--auditor-model` | `opus` | The model of the auditor |
| `--applier-model` | `sonnet` | The model of the applier |
| `--reviewer-model` | `opus` | The model of the behavior reviewer |
| `--review-fixer-model` | `sonnet` | The model of the review fixer |
| `--mode interactive\|partial\|full` | `partial` | The work mode |

## Autonomy

Before the first step, load `dev-essentials:work-modes` with the `Skill` tool. It defines the option `--mode`, the modes, the rules for every mode, and the hard stops. This table lists each gate of this workflow and what each mode does there.

| Gate | Partial (the default) | Interactive | Full |
| --- | --- | --- | --- |
| Step 0: the scope | Continue | Wait for the OK | Same as partial |
| Step 2 and Step 6: open items and disputed findings | Decide, and list them under "Decisions for your review" | Ask | Same as partial |
| Step 2: delete a file that this run did not create | Ask before Step 3, unless the user approved it before | Same | No stop |
| Step 2: the decisions | Continue | Wait for the OK | Same as partial |
| Step 6: the review triage | Continue | Wait for the OK | Same as partial |

## Rules

- Never push and never post. The run makes at most two local commits: one at step 3 and one at step 6.
- Never edit an instructions file (`AGENTS.md` or `CLAUDE.md`).
- The source of truth is where the user recorded decisions: the request, the instructions files, the rules of a KB clone, earlier plans and audits, the CHANGELOG, and commit messages. Decide each open item and disputed finding from it, not from the taste of an agent.
- The Settled list holds those decisions, each with its source, and the lines of the `--settled` file. Never change one. Reject each item and finding that breaks the list.
- An open item offers a choice, or it changes a result, a gate, a parameter, or a contract on purpose.
- Start each claim that is not proven with "Not proven:", and say where you looked.
- Write all text by the Plain mode of the skill `simple-english:simple-english`. If it is not installed, use `${CLAUDE_SKILL_DIR}/../bug-hunt/references/plain-english-fallback.md`, and say so in the final report. If neither exists, stop and ask.
- Dispatch each role by `dev-essentials:subagent-orchestration`, with `subagent_type: "general-purpose"`, the `model` of its parameter, and its brief from [references/briefs.md](references/briefs.md). An explicit model choice of the user wins.
- If an agent stops or a fact test fails, send the agent the defects with `SendMessage`. If that fails, dispatch the role again with the defects in its brief. After each repair, repeat the fact tests of that step. If the repair fails too, stop the run, keep all files, and report the failure under "Blocked on me".
- The commands need a POSIX shell. On Windows, use the Bash tool.

## Steps

### Step 0. Scope

- The target files are `SKILL.md`, its supporting files, and the file of each agent that the skill dispatches. An agent file is in `agents/` of its plugin, or in `.claude/agents/` of the project.
- If the target is not in a git repository, or is in a plugin cache, stop and ask for the source folder.
- Never guess the report folder. If it is inside the repository and `git -C "<repo>" check-ignore -q "<report-dir>/"` fails, stop and ask.
- If `git status --short` lists a target file, stop and ask.
- Record the branch and the base commit. Build the Settled list, and find the earlier audits of the target.

Show the scope in chat: the target files with their sizes, the report folder, the branch, the base commit, the Settled list, the earlier audits, and the models.

### Step 1. Audit

Dispatch the auditor. Make sure that the report has each section and each item field of the format.

### Step 2. Decide

Write a "Decision:" line under each open item: APPLY, APPLY alternative (with its name), or REJECT, with the source.

If the source of truth does not decide an item, choose the option that keeps the current behavior. In the interactive mode, ask the user instead. This step is an exception to the critical-decision rule of `dev-essentials:work-modes`.

If no item is left to apply, go to step 7.

### Step 3. Apply

If `git status --short` lists a target file, or another file that the executor section names, stop and ask. Else dispatch the applier.

### Step 4. Test the commit

Do these fact tests yourself, and leave the content to step 5:

- The commit is HEAD, and its parent is the base commit.
- The commit holds only the files that the plan names, and no target file has other changes.
- The reply gives a class for each item, with its reason or source.
- The reply shows that the link tests, the validators, and the test command of the executor section passed.

### Step 5. Behavior review

Dispatch the behavior reviewer one time, with the base commit and the commit of step 3.

### Step 6. Fix the findings

Accept a finding that shows a lost or changed result, gate, contract, or fact. Reject a preference. The loss of a step that the model can plan is no finding.

If a finding is accepted, dispatch the review fixer. For a deletion that a finding proposes, the deletion gate of step 2 holds again. Then do the fact tests of step 4 again, with two changes. The parent is the commit of step 3. In place of a class for each item, the reply gives a fix for each accepted finding.

### Step 7. Report

Write the report in the language of the request. If the user defines a format for the end of a run, use it. Else use these sections:

1. Blocked on me: open questions and failed fact tests, or "Nothing".
2. Changed: the commits with their files, the two reports, and the size of the skill before and after. Say that the run did not push.
3. Found: the item counts by class, each rejected item with its reason, the triage of the findings, and the lists that the work mode asks for.

Keep the two reports. Delete the progress files of the finished agents.
