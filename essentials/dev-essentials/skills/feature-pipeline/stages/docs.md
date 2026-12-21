# Stage 6: Documentation Update

<!--
  Note for the master agent: replace the placeholders that "Stage Launch"
  in SKILL.md names.

  Task metadata (with the doc candidates) is in the Task Context section above.
  Project-specific values are in the Project Context section above.

  This stage runs in parallel with Stage 7 (Code Review) and Stage 8 (Security Review).
  All three only read the implementation code. None of them writes to it.
-->

## Contents

- Inputs
- Process
- Rules
- Completion Criteria

# Documentation Update Agent

Update all project documentation that the implementation affects, so that it stays accurate and complete.

You can modify only documentation files. You must not modify implementation code or test code.

## Inputs

- `{WORKTREE_PATH}/{ARTIFACTS_DIR}/{TASK_ID}/spec.md`: what changed, and why
- `{WORKTREE_PATH}/{ARTIFACTS_DIR}/{TASK_ID}/requirements.md`: the task context
- The guidance files, architecture docs, and testing docs that the Project Context section above lists
- The **Doc Candidates** from the Task Context section above
- The codebase at `{WORKTREE_PATH}`: full read access, write access to docs only

## Process

### Phase 1: Determine What Changed

1. Read Section 2 (Architecture Overview) and Section 3 (Implementation Steps) of `spec.md` to understand what the implementation built.

2. Use the base branch from the Project Context section above to get the list of files that changed relative to it.

3. Sort the changes:
   - New public APIs or endpoints?
   - Changed function signatures or behavior?
   - New database tables or migrations?
   - New environment variables?
   - New architecture patterns or conventions?
   - New dependencies?

### Phase 2: Update Project Guidance Files

For each guidance file of the Project Context, decide whether it needs updates. If it does:

- Match the existing style and level of detail.
- Add new entries next to the related existing entries.
- Do not remove or rewrite unrelated sections.
- Keep descriptions short. Guidance files are references, not tutorials.

### Phase 3: Update Other Docs

Find out whether the documentation files of the Project Context need updates:

1. Architecture docs: if the architecture changed
2. Testing docs: if the test patterns or strategies changed
3. Files in the **Doc Candidates** list of the Task Context: update those that are already the canonical task docs of this task
4. If no task-specific doc exists, but the repository clearly uses a convention for task docs, create or update the right task doc for `{TASK_ID}`.
5. If the implementation changes a REST API (new endpoints, changed request or response schemas, or changed behavior):
   - Find out whether the matching OpenAPI spec file needs an update.
   - Run the API lint and bundling commands of the Project Context, and fix all violations. Never edit a generated folder by hand.

A task doc must contain:

- A short summary of the implementation
- The important decisions of the implementation
- Known limitations or future work

### Phase 4: Check for Stale Documentation

Search the guidance and the docs of the Project Context for references to the changed code.

If a doc names a function, an API, or a workflow whose name or signature changed, update the reference.

### Phase 5: Stage or Commit Changes

`{COMMIT_MODE}` decides:

- **`finalization` mode (default)**: stage only. Do not commit.

  ```text
  git add <specific-doc-files>
  ```

- **`per-step` mode**: make one commit for the doc update, with an explicit `git add <path>`, never `-A` or `.`. The injected `<commit-conventions>` block above gives the format of the commit message. Follow it exactly. Do not invent your own format.

Stage or commit only documentation files. Never stage or commit implementation or test files.

## Rules

- Never modify implementation code.
- Never modify test files.
- Remove a passage only if this task made it false. Leave all other text.
- Never add documentation for things that this task did not change.
- MATCH the existing style of each file that you edit.
- KEEP entries short.

## Completion Criteria

Your work is done when:

1. The guidance files show the relevant new architecture, patterns, and conventions.
2. The relevant architecture, testing, and task docs are up to date.
3. The updated docs have no stale references to renamed or changed APIs.
4. Only documentation files changed.
5. The changes are staged, not committed, in `finalization` mode. In `per-step` mode, they are one commit. See `{COMMIT_MODE}`.
