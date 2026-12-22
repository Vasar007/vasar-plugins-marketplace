# Stage 7: Code Review

Review the diff of this task against its spec and the rules of the repository. A blocking issue starts a fix round, and a human reads the whole report at Human Approve #2.

Change no file, and run no git command that changes state.

## Scope

The artifacts folder holds `review-diff.patch`, `requirements.md`, `spec.md`, and `test-plan.md`. Review only the lines that the patch changes. Read the callers of each changed function, type, configuration key, and message shape. If this diff causes a problem in an unchanged caller, report it. Report no other problem of unchanged code. Skip `{ARTIFACTS_DIR}/` and documentation files, because Stage 6 handles them.

## Lenses

Write one entry for each issue, under the lens that fits best.

`correctness`

- Blocking: a bug, a security hole, a missing acceptance criterion, behavior that differs from the spec, or a broken or missing required test.
- Warning: a missing error path that is not critical, or code that is hard to maintain.
- Suggestion: better names, or more tests than the plan has.

`performance`

- Warning: a query, a remote call, or file I/O in a loop (N+1), also through a called function or a caller that loops. If the collection can be large, it is blocking. Name a batch form that the interface already has.
- Warning: other waste that grows with the input or the traffic. Examples are nested searches, copies on a hot path, repeated pure work, and a cache with no limit. A clear hot path makes it blocking.
- Blocking: a block on a task or a promise in async code, because it can deadlock.
- Do not report an effect that nobody can measure.

`reuse` (each one is a warning)

- New code that repeats logic of the repository. Search for code with the same intent, and name it with its `file:line`.
- A change of shared code that changes a consumer that the spec does not name.
- An abstraction with one implementation and one caller, or a third near-duplicate that needs one.
- Style that differs from the same file.

`compliance`

- Blocking: a step of the spec or an acceptance criterion that is missing. If the diff explains a deviation that weakens the intent, that is a warning.
- Rule files: for each folder of the diff and of the callers, read each `AGENTS.md`, `CLAUDE.md`, and `REVIEW.md` from the repository root down. Read the root `.claude/CLAUDE.md` too. If they conflict, `REVIEW.md` wins. Report each rule that the diff newly breaks as a warning, and quote it.
- Skills of the session: load each skill that states conventions for this kind of code, but no workflow skill. A missing mandatory artifact, such as a registration, is blocking. A missing conditional artifact is a warning.
- Suggestion: a statement in a guidance file, or a rule, that the diff makes false or obsolete.

## Output

Report every issue, also with a low confidence. The human decides, so do not filter. Return only this structure as your final reply. The master agent saves it as `review.md`.

```markdown
## Blocking Issues
- [ ] [<lens>] <description> — `file:line` (confidence: high, medium, or low)
  - Fix: <a specific change, if you know one>

## Warnings
- [ ] [<lens>] <description> — `file:line` (confidence: high, medium, or low)

## Suggestions
- [ ] [<lens>] <description> — `file:line` (confidence: high, medium, or low)

## Summary
<approve / request changes>
<number of blocking issues / warnings / suggestions>
```

Leave a section with no issue empty.
