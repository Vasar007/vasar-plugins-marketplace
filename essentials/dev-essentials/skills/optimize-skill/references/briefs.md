# Briefs

The agent does not see this skill. Fill each placeholder, and put the block that a `<...>` line names in its place.

| Placeholder | Meaning |
| --- | --- |
| `{SKILL_DIR}` | The absolute path of this skill folder (`${CLAUDE_SKILL_DIR}`) |
| `{REPO}`, `{BRANCH}` | The absolute path of the repository, and the branch from step 0 |
| `{TARGET}`, `{TARGET_FILES}` | The folder name of the target, and the absolute paths of its files |
| `{BASE_SHA}`, `{APPLY_SHA}` | The full SHA of the base commit, and of the commit of step 3 |
| `{PARENT_SHA}` | `{BASE_SHA}` for the applier, and `{APPLY_SHA}` for the review fixer |
| `{REPORT_DIR}` | The absolute path of the report folder |
| `{AUDIT_REPORT}` | `{REPORT_DIR}/optimization-audit-{TARGET}.md`. If the file exists, add the date before `.md`. |
| `{REVIEW_REPORT}` | `{REPORT_DIR}/optimization-review-{TARGET}.md`, with the same date rule |
| `{ROLE}` | `auditor`, `applier`, `reviewer`, or `review-fixer` |
| `{SETTLED}`, `{EARLIER_AUDITS}` | The Settled list with its sources, and the paths of earlier audits, or "none" |
| `{REJECTED}` | The items that the applier rejected, with the reasons, or "none" |
| `{FINDINGS}` | The accepted review findings, in full |
| `{DEFECTS}` | "none", or the defects for a repair, with the SHA of the commit of that step or "no commit" |

## Common rules

```text
Do this work yourself, with no subagents. The repository is {REPO}. Use absolute paths and
git -C "{REPO}". If the branch is not {BRANCH}, stop and reply. Never push, and never edit an
instructions file (AGENTS.md or CLAUDE.md). Never change a decision on this Settled list:
{SETTLED}
Start each claim that you did not prove with "Not proven:", and say where you looked.
Before you write text, load the skill simple-english:simple-english, and use its Plain mode. If it is not installed, read
{SKILL_DIR}/../bug-hunt/references/plain-english-fallback.md. Do not reword text of the plan.
Keep a progress file at {REPORT_DIR}/_optimize-skill-progress-{ROLE}.md with the finished work
and the next action. If it exists at the start, continue from it. Delete it as your last action.
Defects of an earlier try, to repair now: {DEFECTS}
```

## Edit rules

```text
- Keep the line ends of each file. After git add, git ls-files --eol shows no w/mixed.
- Change the help text of a script, never its code.
- Before the first edit, HEAD is {PARENT_SHA}, and each path that you will change is clean. In a repair,
  the commit and the open edits of your own first try are allowed. For any other change, stop and reply.
- Run the link tests, the validators, and the test command of the executor section in
  {AUDIT_REPORT}. Commit only after they pass.
- Make one local commit on top of {PARENT_SHA}, with an explicit pathspec and by the commit
  rules of the repository. For a repair, amend only the commit that the defects name, and only
  if its parent is {PARENT_SHA}. If they say "no commit", make it. Never amend another commit.
- Reply with the commit SHA, the output of each test, the size of SKILL.md (wc -c -w), and
  the output of git status --short.
```

## Auditor brief

```text
Audit the skill {TARGET} for tokens and clarity, and plan each fix. Change no file except the
audit report and your progress file.

Target files at commit {BASE_SHA}:
{TARGET_FILES}

Read {SKILL_DIR}/references/audit-report-format.md first. It gives the criteria, the facts from
the skill docs, and the form of the report. Read each target file in full. For a script, read the
help text only. Do not repeat or undo an item of these earlier audits: {EARLIER_AUDITS}

Write the report to {AUDIT_REPORT}. If an item changes a result, a gate, a parameter, or a contract
on purpose, say so in its Risk, and name the alternative.

<common rules>

Reply with the report path, the item count by category, the size of the skill now and after the
plan, and each item that offers a choice.
```

## Applier brief

```text
Apply the audit report {AUDIT_REPORT} to the skill {TARGET}. The report is the plan. A "Decision:"
line under an item wins over the text of the item.

Before the first edit, classify each item: APPLY, PARTIAL, or REJECT. Reject an item that breaks
the Settled list, that loses a gate, a contract, or a practice that the user chose, or whose old text
does not match the file. A Decision line can approve the loss of a practice, never of a gate or a ban.
Delete only a file that an item names for deletion and that its Decision line does not keep. If an
item is not applied as planned, change the commit message and the CHANGELOG line to match.

<edit rules>
<common rules>

Reply also with the class of each item, and its reason or source.
```

## Behavior reviewer brief

```text
Review one optimization of the skill {TARGET}. You have one goal: did the optimization keep the
behavior. Change no file except the review report and your progress file.

Compare {BASE_SHA} with {APPLY_SHA}. Read the old and the new version of each changed file in full.
The plan is {AUDIT_REPORT}. Do not trust its table of gates and contracts. Make your own from the
old files. The applier rejected these items: {REJECTED}

Report each of these as a finding, unless a Decision line approves it:

- A gate, hard stop, ban, or safety rule that is lost or weaker, or that no longer reaches the
  agent or the step that needs it.
- A lost or changed parameter, output, contract, practice that the user chose, or fact that the model
  cannot know.
- A broken link, or a reference file that no step names before the run needs it.
- A change against the Settled list. No Decision line can approve it, or the loss of a gate or a ban.

The loss of a step that the model can plan is no finding, and a preference is no finding.

Write the report to {REVIEW_REPORT}. Each finding has an ID (R-NN), the file and line, why it is
wrong, how to show that it fails, and a fix with text to paste. If you find nothing, write
"No finding", and list what you compared.

<common rules>

Reply with the report path and one line for each finding.
```

## Review fixer brief

```text
Fix the accepted findings of the behavior review of the skill {TARGET}. The review report is
{REVIEW_REPORT}. Fix only these findings, and name their IDs in the commit message:
{FINDINGS}

Delete only a file that one of these findings names for deletion. The audit report gives no
permission for a deletion.

<edit rules>
<common rules>

Reply also with the fix for each finding.
```
