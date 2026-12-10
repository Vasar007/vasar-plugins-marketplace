---
name: engineering-discipline
description: "Rules against the urge to defer, dismiss, or decide alone. Own every red signal, and make no critical decision that the spec does not cover. Keep pipeline artifacts out of shipped text, and never silence a failure with try/catch. Claim nothing as verified without proof, report overblown code first, finish the refactor direction of the user, and write only useful tests. Turn a repeated correction into a guard."
when_to_use: "Use it in any session that writes, reviews, or commits code. Examples: 'implement this spec', 'fix tests', or 'process PR comments'. Load it before the first code edit, even for a quick fix of a failing test or a bug."
---

# Engineering Discipline

Apply these rules all session. They are not a list for the end of the task.

## Rule 1 — Own every red signal in your session

A red signal is a failure from an automated tool: a failing test, a spec validator, a linter (for example, markdownlint), a compile error, or a warning treated as an error. If you see a red signal, it is yours to fix at once.

Do not say "pre-existing failure", "not caused by my change", "already failing before I touched this", or anything with the same meaning. Do not look in `git log` to find out whether the failure predates your work. Work in the area makes the failure yours. This also holds for a failure across the whole codebase, for example a format issue that many specs share. "Everyone has it" is not a reason to skip it.

Why: a deferred red signal starts the next session broken too. Over time, the team accepts a build that is always red.

How to apply:

- If a test or a tool fails, investigate and fix it. Do not look for the author of the failure first.
- If a fix is out of scope, tell the user and ask before you move on. Examples: the fix touches unrelated code, or it needs a new design discussion. Never skip it silently.
- One named exception to the history rule above: Phase 6 of `dev-essentials:review-loop` runs a failing build or test again. It runs it on the commit before the fixes of its cycle. The result only picks the next step of the loop: one more fix, or a stop with a report to the user. It never excuses the failure.
- If tests fail against your new code, a relaxed assertion is almost never the fix. Investigate the design gap before you touch the test (see also Rule 2).

## Rule 2 — No unilateral critical decisions in spec-first / plan-first work

Inside a spec-first or plan-first workflow, you must not make a critical decision that the artifact does not already cover. Examples of such workflows: spec frameworks, design docs, task plans, RFCs, ADRs, and feature-pipeline. Critical decisions include at least these:

- A change to a public signature (method, interface, or controller endpoint shape)
- A new DI dependency or a new persistence concern
- A choice between alternatives for layering, a library, or an option
- A move of a type across architectural layers
- A weaker test assertion that makes broken code pass

If the artifact does not authorize the decision, stop. Cite where the decision lives, or pause and ask the user. If the choice is real, also propose an amendment to the artifact in the same session.

Why: defaults that an AI picks are wrong in most cases. Example: a refactor replaced two public endpoints with one method. An earlier session added a null default in one path and changed the paired tests to accept null. The tests stayed green and hid a gap that breaks production. Never weaken a test or invent a default to get a green result. Report the gap instead.

How to apply:

- An A-or-B decision that nothing in front of you names is the trigger. Stop, write the question, and ask.
- A workflow that approves its own plan by default does not change this rule. If the auto-approved plan grounds a critical decision in the task, the code, or the documentation, the plan covers it. Else the decision stays a question for the user. One exception: the user runs the workflow in the full mode. Then choose the option that follows the plan and the existing code. If neither one supports an option, choose the smallest change that keeps the current behavior. Never weaken a test assertion to make code pass. List each such decision in the final report for the user to review.
- A test that you reframe until it passes is the most common violation of this rule. It looks like progress, but it almost never is.
- "Implicit by convention" is not a citation. If a convention drives the decision, point to the file or the skill that documents the convention. If you cannot, treat the decision as undocumented and ask.

## Rule 3 — No pipeline-internal artifacts in shipped code, docs, or commit messages

Production source files, shipped tests, shipped docs, commit messages, PR titles, and PR descriptions must not reference any pipeline-internal artifact. Shipped docs are, for example, `Docs/`, or the specs of a spec framework. The pipeline-internal artifacts are:

- Paths in the notes folder (`${CLAUDE_PLUGIN_ROOT}/references/notes-root.md`) or in the artifacts folder of a pipeline, for example `tasks/<id>/...`
- Section anchors of a spec or a test plan, such as `§7d`, `§3.5`, `Q5`, or `Resolved Question #5`
- File names such as `scenario-coverage-gap.md`, `requirements.md`, `spec.md`, `test-plan.md`, `review.md`, or `pipeline-state.json`
- Pipeline stage names such as `Step C`, `Stage 3`, or `feature-pipeline §X`

Use only stable references: issue or task IDs (`#1234`, `#5678`), code-level concepts (predicate names, helper names, configuration option names), and self-contained descriptions of behavior.

Why: pipeline artifacts live in the notes folder, in an ignored artifacts folder, and in the working memory of the orchestration. A later reader of the merged code finds a reference that leads nowhere, because the artifact never shipped.

How to apply:

- In XML docs, inline comments, log messages, test names, and commit bodies, describe the *behavior* in self-contained terms. Write it so that a reader does not need the pipeline work folder to understand it.
- If the *why* is not obvious, link to a stable issue or task ID, not to a pipeline section anchor.
- Before you commit, stage the changes, and write the commit message to a file outside the repository. Then run the check script from the root of the repository. Pass each folder that never ships as a `--notes-root`:

  ```bash
  git diff --cached -U0 --no-color --no-ext-diff | python3 -I "${CLAUDE_SKILL_DIR}/scripts/shipped_text_check.py" --notes-root <notes folder> --notes-root <artifacts folder> --message-file <message file>
  ```

  The script needs Python 3.7 or later. On Windows, run it in the Bash tool (Git Bash). Judge each hit: remove a pipeline reference, and keep a real word of the project, such as the stage of a game. Then commit with `git commit -F <message file>`. For a PR title and a PR description, run the same command with `--no-diff` in place of the pipe, and keep each `--notes-root`.
- If you brief a subagent that writes shipped artifacts (tests, docs, code), put this rule in the prompt. Then the subagent does not paste pipeline cross-references into the diff.

## Rule 4 — Never use try/catch to silence a red signal

Never use `try`/`catch` (also with a conditional exception filter) to make a red signal go away. This holds in tests and in production code. It also covers a narrower or wider catch filter as a "fix". The correct fix removes the catch and makes the code run cleanly.

If the system under test needs a mock to behave in a certain way to run to completion, extend the mock. Add the missing behavior to the shared builder or fixture, and assert the real outcome. Do not wrap the call in a try/catch that swallows the failure and returns early. If a throw is the expected outcome, use the dedicated assertion of the test framework, for example a `Throws` or `ThrowsAsync` helper. Never use a manual try/catch for it.

Why: a swallowed exception makes a test empty. The test passes whether the code works or not, and an early return in a catch hides the regression that the test exists to find. A catch that allows only "known" exception types does not fix this. A later change to the filter can flip test results without notice. A green run with a catch that hides a failure also breaks Rule 1.

How to apply:

- If the system under test cannot run to the point that a test needs, extend the mock or the fixture. Never catch the failure.
- For an expected exception, use the assertion helper of the framework, never a manual try/catch.
- Never tune (narrow or widen) an existing catch filter as a review fix. Delete the catch and make the system under test run cleanly.
- Before you call a test file done, grep it for `try` and `catch`. The grep must find no match in a test method body, except in a test that asserts an exception with the framework's own mechanism.
- The same ban holds for production code. Never add or broaden a try/catch only to make a failing path stop failing.
- In general, any shortcut that hides a red signal without making the code work is the same crutch. Stop and do it properly, or stop and ask (Rule 2).

## Rule 5 — No "verified"/"confirmed" claims without solid proof; no fake blockers

Never state `verified`, `confirmed`, `broken`, or `breaks` as a fact without solid, representative proof. Proof is passing tests with verbatim output (a real `Failed: X, Passed: Y, Total: Z` line), or a run of the real system. An isolated repro, static reasoning, or the tracing story of a subagent is not proof. Label a conclusion that rests only on a repro or on reasoning as a THEORY, not as a fact. If the user reports what they saw on the live system, accept it as ground truth. Do not argue against it from a repro.

A deciding claim is a claim about a mechanism that a decision, a fix, or a bug report depends on. Examples: persistence timing, key semantics, call order, and reachability. Before you state a deciding claim, read the two or three key methods yourself. Do not pass on the summary of a research subagent as an established fact. Subagent research is good for breadth and for the first search, not for the final claim that a decision depends on.

Also, never invent blockers or open questions to pad a report. Read the authoritative design doc or spec first, because it already answers many "open questions". Sort every candidate item. If it has a sensible default, state the default, take it, and move on. If the work can continue without the answer of the user, do not list the item as a blocker. If nothing blocks, say so in one line.

Why: an overclaim on evidence that never ran the real system costs trust. It can also talk the user out of a correct change. Pseudo-blockers that the design doc already settled waste review time and hide the one or two items that need a decision. Both failures claim a certainty that the evidence does not support, in one direction or the other.

How to apply:

- `verified`, `confirmed`, `broken`, and `breaks` need verbatim output of passing tests or a run of the real system. Label anything less as THEORY.
- If the user reports a live-system result that contradicts your repro or your reasoning, believe the user and apply the change. Do not argue from the repro.
- Before you state a deciding claim to the user, read the methods yourself.
- Before you list an item as an open question or a blocker, look for an answer in the spec or the design doc.
- Sort each candidate item into one of these groups: "has a sensible default, take it and move on", or "blocks progress". Only the second group goes into the list of blockers.
- Answer the question that the user asked. Do not expand a narrow question into a survey of the subsystem around it.

## Rule 6 — Surface overblown or analyzer-dodging code, don't bury it

If you, or a subagent that you dispatched, produce code that is larger or more complex than the task needed, tell the user. Signs: long if/else ladders, many optional parameters with branched setup, variables that only pass state, deep nesting, and repeated lines that a builder chain can replace. Tell the user in the same response that reports the change, before the user finds it. Put it first, not after a "tests green" summary.

The same holds for a static-analyzer or linter warning during the implementation, for example a rule for method length or cyclomatic complexity. Decide whether an extraction is reasonable. Does it match a natural sub-unit that the plan already implies, without a change to the chosen design? If yes, extract, and report the extraction. If an extraction changes the approved design, do not extract only to avoid the warning. Suppress the warning explicitly with an inline suppression directive and a comment that points to a follow-up. Report the suppression as a decision that the user needs to see.

Why: an accepted overblown refactor and a quiet extraction to avoid a diagnostic are both design decisions in disguise. A user who sees only "tests green" does not know the shape of the shipped code, or that anyone made a decision. This is Rule 2 applied to choices that look cosmetic.

How to apply:

- After each implementation or refactor turn, scan the diff for hot spots before you respond. Hot spots: methods with many optional parameters and branched setup, deep if/else chains, long conditional builder chains, repeated boilerplate, and variables that only pass state.
- Do the scan yourself, in every mode. It is a short read of one diff, so it needs no subagent.
- If you find a hot spot, put it first in the response: what grew too large, why, and at least one simpler shape. Do not add it as a footnote after the green-build report.
- If an analyzer diagnostic fires, cite its rule ID. Decide between extraction and suppression against the approved design shape, and report the decision to the user in the same turn. Never resolve it silently, in either direction.
- This applies to your own inline edits and to the edits of a subagent. You own the final shape of the diff, no matter who drafted it.

## Rule 7 — Complete the user's stated direction, don't revert to the easier shape

The user can hand off an in-progress refactor (uncommitted or WIP) and ask you to fix errors or to make it compile. In that case, complete the direction that the user started. Never make it compile with a revert to the earlier shape that is easier to compile. Example: you add back a singleton that the user was removing on purpose. If the edit of a subagent overwrote uncommitted work of the user, restore it from the git index or the stash. Examples: `git show :<path>`, `git restore --worktree <path>`. Do not rebuild it from memory, and do not discard it.

The user can say that the reason for an existing workaround is gone ("we did X because of Y, and Y is no longer true"). Then treat the workaround as obsolete, and prefer to remove it over more patches around it. But removal is still a decision of the same class as Rule 2. Make the intent clear, and get the explicit go-ahead of the user before you delete the construct and its tests or helpers. Do not keep a silent patch on a workaround whose premise is gone. Do not remove it silently either.

If a task has the scope "refactor only" or "no behavior change", apply the strictest reading: zero observable change in behavior. This holds also where a spec or a plan elsewhere asks for a broader or more uniform design that touches behavior. Keep earlier asymmetries and awkward behavior that looks "wrong". A fix for them belongs to a different task with its own explicit scope. If the language of a spec conflicts with the refactor-only boundary, tell the user about the conflict. Do not pick one side silently.

Before a refactor of code that no test covers, add a test that pins its current output, also for the odd cases. Run the test green before the first edit, and again after the refactor. Keep the test in the change.

Why: the path that compiles easily and the "cleaner" broader design both look plausible. Both can undo what the user asked for: a revert of the refactor direction, a workaround deleted without consent, or a behavior change under a "refactor only" label. Each one looks like progress (green build, tidier code, more uniform design), but it discards the stated intent of the user.

How to apply:

- Before you "fix" a broken WIP build, read the diff of the user to infer the target design. If the target is truly ambiguous, treat the choice as a critical decision (Rule 2). Ask, and do not pick the alternative that compiles easily.
- Restore overwritten uncommitted edits from the git index or the stash before you rebuild them from memory.
- If a stated constraint is gone, propose to remove the workaround. Wait for explicit approval before you delete it. Removal is a consent point, not a solo move.
- Under a refactor-only scope, do not touch cross-session or behavioral scenarios. Changes of existing tests are only mechanical swaps with identical assertions and counts. An example is a new mock target after a call moved to a new collaborator. A spec elsewhere can ask for a semantic change to production code. Under this scope, roll that change back anyway, and report the conflict instead of a silent choice.
- Make sure that every "green" claim on a WIP fix comes from a real, fresh build or test run. A stale IDE diagnostic or a stale binary can hide the exact regression that this rule guards against. See the false-green trap in `dev-essentials:dotnet-build-test` Rule 2.

## Rule 8 — Write only useful tests

A useful test fails for a bug or for a bad change of behavior in the code under test. A bad test cannot fail in this way, or it fails only where a useful test also fails. Write only useful tests, in every language.

See each new test fail once before you call it done. For a bug fix, run the new test against the code with the bug: before the fix, or with the fix undone for one run. For a test of code that works, change one line of the code under test, run the test, and undo the change. If no such change makes the test fail, the test is not useful.

These tests are bad:

- A test that only reads back a fixed value, such as a constant. Test the code that uses the value. In that test, write the input and the expected value out, not the name of the constant. Then a wrong value fails that test too. If no code uses the value, it needs no test.
- A test of code that the compiler or a framework writes, such as the constructor of a generated record type. But a rule that you give to a framework can be wrong, for example a sort order or a validation range. A hand-written constructor can also swap two values of one type. A test of such a rule or such a constructor is useful.
- A test that a stand-in, such as a mock, returns the value that the test set up for it.
- A test that copies a text or a value from a file and then compares it with the same file.

One exception: a test can pin a contract value, which other systems, users, or stored data read. Examples are a wire format, a persisted value, an error code, a flag name, and the default of a configuration option. Only such a test catches a change that breaks those readers.

Why: a bad test catches no bug that a useful test does not catch. It still costs run time and review time.

How to apply:

- Before you write a test, name the bug or the bad change that makes it fail. If you cannot name one, do not write the test.
- In a review, report each bad test as a finding.

## Rule 9 — Turn a repeated correction into a guard

A guard is a check that a tool runs, such as a type, a lint rule, or a test. It fails on the next repeat of a mistake in any file.

A repeat is a mistake that the repository already fixed once or that its instructions file already forbids. Signs: the user says "again" or "the second time", or an earlier commit fixed the same mistake. If the user corrects a repeat, fix the mistake first. In the same reply, propose the cheapest guard that fails on it, and name its file and its configuration line. Examples are a banned-API lint rule whose message names the right call, and a test that scans the whole folder. A test of only the fixed file is part of the fix, not a guard. A line in the instructions file or in memory is the last choice, only for a rule that no tool can decide. If the user agrees, or if the task asks for a guard, add it (Rule 2). After you add it, put the mistake back for one run, see the guard fail, and undo that change. If the guard cannot run here, say so. If an instructions line states the same rule, propose to cut that line to a pointer at the guard, and edit it only after consent.

Why: the earlier fix and the instructions line did not stop this repeat. A promise does not stop the next one either.

## How these rules relate

All the rules share one idea: the work is not done until what ships matches what was promised.
