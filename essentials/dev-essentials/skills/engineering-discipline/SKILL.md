---
name: engineering-discipline
description: "Rules against the urge to defer, dismiss, or decide alone. Own every red signal, and make no critical decision that the spec does not cover. Keep pipeline artifacts out of shipped text, and never silence a failure with try/catch. Claim nothing as verified without proof, report overblown code first, finish the refactor direction of the user, and write only useful tests. Turn a repeated correction into a guard."
when_to_use: "Load it first in any task that can change code, even a quick bug fix or a failing test. Use it also to review or commit code. Examples: 'implement this spec', 'fix tests', or 'address this review comment in the code'."
---

# Engineering Discipline

Apply these rules all session.

## Rule 1 — Own every red signal in your session

A red signal is a failed test, a compile error, or a linter or validator failure. Stop even for an earlier failure.

- Outside scope, tell the user and ask what to do. A worker reports to the lead, who asks the user. Wait for the answer before any work resumes.
- In scope, fix the cause. If a test fails against your new code, look for the defect in the code or design. Keep the assertion.

You can run an older commit to find the cause, never to excuse the failure. Do not search the history for its author.

## Rule 2 — No critical decision alone in spec-first or plan-first work

These decisions are critical:

- A change to a public signature
- A new dependency or a new persistence concern
- A choice of a layer, a library, or a design that the plan leaves open and that is hard to undo
- A move of a type across architectural layers
- A weaker test assertion

If the spec, the plan, the code, or a documented convention settles the decision, cite it and go on. Else stop, and ask the user. Ask also about two readings of the task with different results. For any other choice, take a sensible default and go on.

In the full mode, choose the option that follows the plan and the existing code. If neither one supports an option, choose the smallest change that keeps the current behavior. List each such decision in the final report. Never weaken a test assertion to make code pass, in any mode.

## Rule 3 — No pipeline-internal artifacts in shipped text

These rules hold for code, tests, docs, and commit messages. They also hold for the text of a pull request, and for each comment or reply on GitHub or in a tracker. Such a text never names:

- Paths in the notes folder (`${CLAUDE_PLUGIN_ROOT}/references/notes-root.md`) or in the artifacts folder of a pipeline
- Files such as `requirements.md`, `spec.md`, `test-plan.md`, `review.md`, or `pipeline-state.json`
- Section anchors such as `§7d` or `Q5`, and stage names such as `Stage 3`

Describe the behavior itself. For the reason, link to an issue or a task ID. Put this rule into the brief of each subagent that writes shipped text.

Before a commit, stage the changes, and write the commit message to a file outside the repository. Then run this script from the root of the repository, with one `--notes-root` for each folder that never ships:

```bash
git diff --cached -U0 --no-color --no-ext-diff | python3 -I "${CLAUDE_SKILL_DIR}/scripts/shipped_text_check.py" --notes-root <notes folder> --notes-root <artifacts folder> --message-file <message file>
```

It needs Python 3.7 or later, and on Windows the Bash tool. Remove each pipeline reference that it finds, and keep a real word of the project. Commit with `git commit -F <message file>`. For the text of a pull request, run it with `--no-diff` in place of the pipe.

## Rule 4 — Never hide a failure behind try/catch

Never add, widen, or narrow a catch to hide a failure, in tests or in production code. At a system boundary, keep the error handling that the contract requires. Without a contract or a proven defect that requires it, do not change a catch. Never turn an unexpected failure into success.

If a mock lacks a behavior, extend the mock. For an expected exception, use the assertion of the test framework, not a manual catch. The body of a test method holds no `try`/`catch`.

## Rule 5 — No "verified" without proof, and no fake blockers

Say `verified`, `confirmed`, or `broken` only with proof: the verbatim result line of a test run, or a run of the real system. An old binary can give a false green. Call a conclusion from reasoning or from an isolated repro a THEORY. What the user saw on the live system is a fact.

Before you state how a mechanism works, and a fix or a decision depends on it, read the key code yourself. The summary of a subagent is not enough. The verdict of a verifier or a reviewer that cites the lines is enough.

Do not list a question that the design document answers or that a sensible default settles. If nothing blocks, say so in one line. Answer the question that the user asked, and not a wider one.

## Rule 6 — Report overblown code first

If the change is larger or more complex than the task needs, say so at the top of the reply. Say what grew too large, why, and one simpler shape. This also holds for the code of your subagents.

If an analyzer reports a method as too long or too complex, extract a part only if it fits the approved design. Else suppress the warning inline with a reason. Name the rule ID and your choice in the reply.

## Rule 7 — Complete the direction of the user

If the user hands over an unfinished refactor, read their diff for the target design, and finish that design. Never make it compile with a step back to the old shape. If the target is not clear, ask.

If a subagent overwrote uncommitted work of the user, restore it from the git index or the stash, for example with `git show :<path>`. If it is not there, stop, and tell the user. Never rebuild it from memory, and never discard it.

If the user says that the reason for a workaround is gone, propose to remove the workaround. Get their go-ahead before you delete it, its tests, or its helpers.

"Refactor only" means no change in behavior, also not of odd behavior and not where a spec asks for more. Report such a conflict. Keep each existing test case and its assertions. If no test covers the code, first add a test that pins its current output, also for the odd cases. Run it green before the first edit and again after the refactor, and keep it in the change.

## Rule 8 — Write only useful tests

A useful test fails for a bug or for a bad change of behavior in the code under test. Before you write a test, name that bug. See each new test fail once: against the code with the bug, or with one line of the code under test changed for one run.

Do not write these tests, and report them in a review:

- A test that reads back a constant. Test the code that uses it, with the expected value written out.
- A test of code that the compiler or a framework writes. A rule that you give to a framework, such as a sort order or a validation range, does need a test.
- A test that a mock returns what the test set up.
- A test that compares a value of a file with the same file.

A test can pin a contract value that other systems, users, or stored data read. Examples are a wire format, an error code, a flag name, and a default.

## Rule 9 — Turn a repeated correction into a guard

A guard is a check that a tool runs, such as a type, a lint rule, or a test over the whole folder. It fails on the next repeat of a mistake in any file.

A repeat is a mistake that the user names as one, that an earlier commit fixed, or that the instructions file forbids. Fix it first. In the same reply, propose the cheapest guard, and name its file and its configuration line. A test of only the fixed file is no guard. A line in the instructions file is the last choice, for a rule that no tool can decide.

If the user agrees, or if the task asks for a guard, add it. Then put the mistake back for one run, see the guard fail, and undo that change. If the guard cannot run here, say so. If an instructions line states the same rule, propose to cut it to a pointer at the guard. Edit that line only after consent.
