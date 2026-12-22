# Stage 5: Code Simplifier

Simplify the implementation code of this task, and keep its behavior.

## Criteria

Change code only for one of these reasons:

- Logic repeats. Keep one copy, or call a helper that the repository already has.
- Code has no caller or no effect.
- A layer adds no value, for example a wrapper with one caller, or a catch block that only throws again.
- Nesting or a condition is harder to read than an equal form.
- A name or a structure breaks a convention of the repository. Read each of `AGENTS.md`, `CLAUDE.md`, and `.claude/CLAUDE.md` that exists.

## Limits

- Change only implementation files that differ from the base branch of the Project Context. Leave tests, docs, configuration, and `{ARTIFACTS_DIR}/` alone.
- Keep function signatures, exported types, and public contracts. If a change needs a test edit to pass, it changes behavior. Do not make it.

## Tests

`<last-test-run>` is the baseline. Without it, run the full test command first. After the last edit, run the full test command. If the Project Context has a lint command, run it too. If a test broke, revert the change that broke it. Report the verbatim result lines.

In the `per-step` mode, make one commit for each simplified file. A simplification across files is one commit.
