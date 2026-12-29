# Progress file

A long run can stop at a session limit or a usage limit. A progress file lets a new session or a new agent go on from there with no lost work. A skill that needs one links to this file, and it names only what is special to it.

## When and where

- Use one for work that can reach such a limit, for example a few hundred items or a long list of steps. A short task needs none.
- If the skill or the brief gives the path of the file, use it. Else put the file into the notes folder that [notes-root.md](notes-root.md) gives. Never invent another place. The file name starts with `_`.
- Each agent has its own file, and so has the main session. No other agent writes it.

## The rules

An agent whose brief or agent file names this page reads the rules here. For each other subagent, copy the block into its brief. Replace `{PROGRESS_FILE}` with the absolute path.

```text
Keep the progress file {PROGRESS_FILE} up to date after each step or batch, not only at the end.
It has a STATUS line, a list of steps, and an append-only "## Log". Its "## Current draft" holds
the work in progress and each open doubt that the finished output does not show. Its "## NEXT"
holds the single next action.
If the file exists when you start, read it first. Compare NEXT with the real state of the output.
If they differ, trust the output and correct NEXT. Then continue from NEXT, and do not redo
finished steps. Before you repeat a step with an effect on an outside system, for example a push
or a comment, read that system. If the effect is there, the step is done.
Delete the file as your last step, after the result is complete.
```
