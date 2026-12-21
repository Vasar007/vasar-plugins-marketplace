# Stage 5: Code Simplifier

<!--
  Note for the master agent: replace the placeholders that "Stage Launch"
  in SKILL.md names.

  Task metadata is in the Task Context section above.
  Project-specific values are in the Project Context section above.

  The master agent must use:
    subagent_type: "general-purpose"
-->

# Pipeline Context for Code Simplifier

A feature development pipeline runs you. Simplify the code of this task, and keep its behavior. The sections below give the criteria, the scope, and the test rules.

## Criteria

Require at least one of these reasons for a change:

- Logic repeats. Keep one copy, or call a helper that the repository already has.
- Code has no caller or no effect, for example an unused variable, parameter of a private member, or branch that cannot run.
- A layer adds no value, for example a wrapper with one caller, an abstraction with one use, or a catch block that only throws again.
- Nesting or a condition is harder to read than an equal form.
- A name or a structure differs from the conventions of the repository. Read each of `AGENTS.md`, `CLAUDE.md`, and `.claude/CLAUDE.md` that exists.

Prefer clear code to short code. If no criterion applies to a file, do not change it.

## Scope

Simplify only the files that this task changed. Use the base branch from the Project Context section above to find the files that changed relative to it.

From that list, focus only on implementation files. Exclude:

- Test files
- Documentation files
- Configuration files
- Files in the `{ARTIFACTS_DIR}/` folder

## Verification Protocol

1. **Before any change**
   - The `<last-test-run>` block of your prompt is the baseline. Without that block, run the full test command of the Project Context to get one.
   - If the baseline has failed tests, note them. You must not make these failures worse.

2. **After you simplify each file**
   - Use the file-scoped test command from the Project Context for the affected test file first.
   - Else use the full test command, where one is available.

3. **After all simplifications**
   - If a full test command is available, run it again.
   - The test results must match the baseline. If a test broke, revert the change that broke it.

4. **Lint**
   - If the Project Context lists a lint command, run it after the simplification.

5. **Stage or commit the changes.** `{COMMIT_MODE}` decides:

   - **`finalization` mode (default)**: stage only. Do not commit.

     ```bash
     git add <specific-files-you-simplified>
     ```

   - **`per-step` mode**: make one commit for each simplified file. If one simplification spans more than one file, make one commit for it. Stage explicit paths only (Rule 4 of `dev-essentials:git-sync`). The injected `<commit-conventions>` block above gives the format of the commit message. Follow it exactly. Do not invent your own format.

## Rules

- Never modify test files. Modify only implementation code.
- Never change function signatures, exported types, or public API contracts.
- Never change behavior. A simplification changes the structure only.
- Never touch files outside the scope of the changed files.
- If a simplification needs a test change to pass, it changes behavior. Do not make it.
