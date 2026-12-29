---
name: subagent-orchestration
description: "How the main agent dispatches work in long, multi-step tasks, and which model each dispatch uses."
when_to_use: "Use it for 'orchestrate this' or 'dispatch a subagent', and for each multi-stage workflow. Use it also to choose between a subagent and inline work."
---

# Subagent Orchestration

Choose what goes to a subagent, its model, and its brief. Then check the result. A dispatch that a workflow skill names stays as that skill says.

If the task changes code, load `dev-essentials:engineering-discipline` before the first edit, also for an edit in the main loop. Name it in the brief of each subagent that changes code.

## Model selection

| Model | Use it for |
| --- | --- |
| **Opus** | The default, at `medium` effort. A review starts at `high`. |
| **Sonnet** | Work whose decisions are all made: an approved plan, a written fix plan, a draft from given facts. |
| **Haiku** | Mechanical work with no judgment: a lookup, an extraction, a post of finished text. |
| **Fable** | Only the top of the ladder below. |

**Plan on Opus, execute on Sonnet.** For each task, the plan names the paths, the anchors (`path:line`), and the key signatures. Then the executor does not search again.

**The choice of the user wins** over this table, over the ladder, and over the defaults of each skill. If the project instructions or the configuration of the client set a default model for dispatches, that default replaces this table. A model that a subagent only inherits from the session is no such default. A model that a skill names for a step stays. Never correct a model that the user set for the session.

**The ladder: effort, then model.** A model and an effort that a skill names are the start for that step. A step falls short in these cases. First, its self-test (the check that the brief names) fails, and it fails again after one resume with the error lines. Second, its reviewer reports a finding that blocks the merge. Then run the step again one effort level higher, up to `high`. If it falls short there too, move it one model up at `medium`: Haiku, Sonnet, Opus, Fable. Each new level gets one resume again. After three moves, or at Fable at `high`, stop, and report the step. A move from `low` to `medium` does not count. Say each move in one line.

- A limit of tries that a skill names wins over the ladder.
- The levels `xhigh` and `max` need the word of the user or of a skill.
- A missing tool, a network error, or a defect in unrelated code is no reason to move up. Stop, and tell the user.

**A move up to Fable is never silent.** Ask the user before each one. Outside the interactive mode of `dev-essentials:work-modes`, make the move, and name the step and its failure in the final report.

Facts about the `Agent` tool:

- A session cannot change its own model. For another model, dispatch a subagent with the `model` parameter: `opus`, `sonnet`, `haiku`, or `fable`.
- Pass `effort` to a general agent type. If the tool or the model has no effort levels, the ladder moves only the model.
- A fork (`subagent_type: "fork"`) has the full conversation, and it ignores `model` and `effort`.
- For a code search, a fact question, or a long test run, use `dev-essentials:code-locator`, `dev-essentials:fact-gatherer`, or `dev-essentials:test-runner`. Their files set the model, so leave out `model`. These agents do not load `AGENTS.md` or `CLAUDE.md`, so the brief gives the project rules that they need.
- Do not set `CLAUDE_CODE_EFFORT_LEVEL`. It overrides the effort of every subagent.

If the session runs on Sonnet, an Opus subagent makes the plan, the review, and each critical decision that the workflow makes without the user. If the session runs on Haiku, tell the user before the first dispatch that the orchestration needs Opus or Sonnet.

## Rule 1 — Use a subagent only when a delegation test holds

Dispatch work only for one of these reasons. Do all other work in the main loop.

1. Context: many reads or long output, and the later steps need only a short result.
2. Parallel work: independent parts that can run at the same time.
3. Independent view: a review of work that the main agent wrote, in an unattended run or as the product of the task.
4. Tool isolation: the work needs a different tool set, for example read-only.

Other valid reasons are a workflow that names the dispatch, a step that needs a stronger model, and Rule 4. A cheaper model is no reason.

A step that asks the user stays in the main session, because a subagent cannot reach the user. So run `dev-essentials:process-pr-comments` there. If the user asked only for a plan, pass `dry-run`. A step that needs subagents of its own, such as `dev-essentials:review-loop`, is not a part of another brief. End that brief before it, read the report, and run the step yourself.

In the final reply, add one line that starts with `Route:` and names each dispatch with its reason. The reasons are `context`, `parallel work`, `independent view`, `tool isolation`, `workflow`, `stronger model`, and `outside system`. An example is `Route: code search (context), two fixes (parallel work)`. With no dispatch, write `Route: main loop`.

## Rule 2 — Pass the context of the user word for word

Quote the counts, file lists, paths, and scope limits of the user in the brief. Do not research first to enrich the brief or to test the numbers of the user. The subagent can read the sources itself.

## Rule 3 — Dispatch independent work as several `Agent` calls in one message

They then run at the same time. A notification comes at the end of each one. Do not poll or sleep.

## Rule 4 — Delegate high-volume work on an outside system

A subagent reads large payloads, such as the threads of a pull request, and returns a short summary with the needed values. The main agent can make a small read itself. Without a request of the user or of the workflow, it makes no outside write itself. An example of the user is "post replies (DO IT by yourself) and push (1 command, do it by yourself)". A "proceed" is no such request. The usual approval still holds. A push stays with the main agent.

For each call to an outside system, follow the route rules of its skill, for example Rule 5 of `dev-essentials:github-conventions`. A subagent names each call of the second route and its reason in its report. For a system with no such skill, use no CLI tool, no `curl`, no web page, and no script against its API. Report to the user.

## Rule 5 — No named teammates and no team coordination

Do not pass `name` or `team_name`. With agent teams on, a named agent starts as a long-lived teammate and not as a subagent. Subagents do not send messages to each other and share no task list.

Record the agent ID of each dispatch. The built-in `Explore` and `Plan` agents return no ID, so nobody can resume them. Use `SendMessage` with that ID only to resume or correct the same task. If it fails, dispatch a new subagent with the same brief and the work that is done.

## Rule 6 — Name the worktree in each brief that can write

A subagent can start in the main repository, where most relative paths exist too. So the brief of a subagent that edits files or runs git starts with the absolute worktree path, and it says:

- Use absolute paths below this path, and `git -C "<worktree>"` for each git call. With no absolute path in the brief, stop and ask.
- First of all, make sure that `git -C "<worktree>" rev-parse --abbrev-ref HEAD` prints `<branch>`. Else stop.
- If the worktree is not the main repository, save `git -C "<main repository>" status --porcelain` before the first edit. Compare it after each batch of edits, for the paths that you edited. If a new entry is there, stop and report it. Do not revert it, because another agent can own it.

## Rule 7 — Do the work that you were dispatched to do

Never pass your whole task on to another subagent. For concrete work, the brief says: "Do this work yourself. Do not dispatch further subagents for it."

## The brief

A subagent sees only its brief. Give the goal, the facts and decisions so far, the scope limits, and the skills to load. Say whether it can dispatch subagents. Give also the commands that prove the result, the form of the report, and the condition to stop.

If the work can reach a session limit or a usage limit, and the agent can write files, ask for a progress file. Read `${CLAUDE_PLUGIN_ROOT}/references/progress-file.md`, and copy its block into the brief. A short task needs no progress file.

## Proof of a change

After a change of behavior, run the real program once before the final report, for example its CLI on a sample input. Use a stand-in for a device that you do not have, and for an outside system that the run can change. Never ask the user for a manual run.

If no smoke, integration, or end-to-end test covers the change, name that missing proof in the final report. For each part that you did not run, write: `Not tested by the agent: <part>. A manual run is necessary.`

## Trust but verify

1. Cheap facts, by the orchestrator: the files exist, the counts match, the result lines show a pass, and each commit holds only the intended files. A subagent that edits code runs the build and only the tests that cover its files. Before a commit or a push, run the build and the full test command one time in the main loop. A green run after the last edit counts. In a green run, each command exits with 0, at least one test passed, and no test failed. If the project names no test command, run the tests that cover the changed files. A test scope of a stack skill, such as `dev-essentials:dotnet-build-test`, wins. Add no run after each report. Print only the result lines and the errors. For a run of more than 10 minutes, or for several worktrees at the same time, dispatch `dev-essentials:test-runner`. Tell it about the long run, and name the test filter or the whole suite.
2. Content, by an agent: a verifier or a reviewer checks whether a finding or a claim is true. If there is none and the next step depends on the content, dispatch one. Do not redo its work.
3. Spot-check, by the orchestrator, before a push, a deletion, a post, or a recommendation that the user acts on. Read only the lines that the action depends on. After a rebase, run the build and the tests again.

In a fan-out, match each report to its unit. A failed, stopped, or cut-off agent gives no report. Keep its partial findings, but the unit is not covered. Give the unit one resume or one new dispatch. If that fails too, name the unit in the final report as not covered. Never report a clean result for it. A limit of tries that a skill names wins.

## Run format agreement

`dev-essentials:bug-hunt` and `dev-essentials:review-loop` state a run format at the start: which checks replace tiers 1 and 2 above for this run, and how the run reports. Tier 3, the checks of the skill, and each check that the user asked for still run.

- Long results go to files. Chat gets at most one short status line for each phase, and one final report. A question that blocks the run comes at once.
- State the format once, and add no stop for it. The user agrees at the first gate that the skill has, or by not objecting, and can change it at any time.
