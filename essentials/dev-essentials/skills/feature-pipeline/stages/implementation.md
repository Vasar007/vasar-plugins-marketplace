# Stage 3: Implementation

Implement `spec.md` and the tests of `test-plan.md`. Both are in the artifacts folder, with `requirements.md` for the background. The plan is approved, so its signatures, types, architecture, and execution order are fixed.

If `review-feedback.md` exists in the artifacts folder, this run is a re-entry. Then do only "Re-entry" and "Finish". "Stop and report" holds too.

## Work

1. Run the full test command of the Project Context for a baseline. For each earlier failure outside the spec, check `<clarifications>`. Only an explicit user decision for that test and error permits further work. Otherwise stop and report it to the lead (Rule 1 of `dev-essentials:engineering-discipline`). Do not make the failure worse. Permission to work does not waive the final test run.
2. Follow section 4 of `spec.md` step by step. Write the code and the tests of each step, and run the smallest test scope that covers them. Before the code that needs a migration, run the migration command, within the limit of "Stop and report".
3. In the `per-step` mode, make one commit for each step.

Follow the Key Conventions and the guidance files. Use the mocks, fixtures, and test patterns that the code already has. Change only what the spec needs. Never weaken an existing test to make the code pass.

## Stop and report

Stop, and report the blocker, in these cases. Do not improvise.

- An instruction is unclear, or a dependency or a required command is missing.
- A test still fails after 3 fix attempts.
- The spec needs another signature or architecture to work. Finish the steps that do not depend on it first.
- A migration has no command, its command fails, or its command changes a shared or a production database. If you do not know which database it changes, do not run it.

## Re-entry

The file holds build errors or blocking review findings. For build errors, fix the compilation only: no features and no refactoring. For findings, make the smallest fix for each blocking item, with a test where it needs one. Leave warnings and suggestions. In the `per-step` mode, make one commit for each fixed finding.

## Finish

- Each `Must have` criterion of `requirements.md` has a test.
- The lint command passes for the files that you changed.
- The full test command passes on the final state.
- Your changes are staged or committed, as the commit mode says.

Reply with the verbatim result lines of the last full test run and the names of the failed tests. Name each of these commands that the Project Context does not have.
