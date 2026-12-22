# Stage 2: Spec & Test Plan

Design the change, so that the implementation stage needs no design decision of its own. Read `requirements.md` in the artifacts folder, the docs that the Project Context lists, and the code and the tests that the change touches.

Add nothing that the acceptance criteria do not need. You can propose to defer a costly `Could have` criterion under "Resolved Questions".

## Questions

Ask if an answer changes the scope or an acceptance criterion, and neither the code nor the docs settle it. If you have no such question, write both files. If you have one, write no file, because you cannot ask the user yourself. Then end with a reply that starts with the line `QUESTIONS:`. Give at most 6 numbered questions, each with its options and your recommendation (`Recommended: <option>`). A `<clarifications>` block in this prompt holds the answers to earlier questions. Treat them as facts.

## Output 1: `spec.md`

Write it in the artifacts folder, before the test plan, with these headings:

```markdown
## 1. Resolved Questions

<for each open question of the requirements: the question, the recommendation, your decision (Accept or Modify), and the reason. Mark a decision that only the user can make as open.>

## 2. Architecture Overview

<how the change fits into the existing architecture>

## 3. Implementation Steps

### File: `path/to/file.ext` (new | modify)

**Purpose:** <what this file does after the change>

**Step N.1:** <the change, with exact signatures and types, and no bodies>

**Dependencies:** <the imports that the file needs>

**Callers to update:** <each caller of a changed signature, with its file and function>

## 4. Execution Order

<all steps in order. Each step is one change with its tests and its test command, and leaves the tests green. A migration runs before the code that needs it.>

## 5. Database Migrations

<only if the task needs one: the content, the order, the rollback, and the migration command>

## 6. Edge Cases & Error Handling

<for each case: the handling, the responsible code, and what the caller sees>
```

## Output 2: `test-plan.md`

Write it in the artifacts folder, with these headings:

```markdown
## 1. Test Strategy Overview

<framework, file layout, and the test commands of the Project Context. Mock only external services and the database.>

## 2. Test Cases

### <acceptance criterion>

| Test file and name | Setup / Mocks | Input | Expected behavior |
| --- | --- | --- | --- |

**Mocking details:** <what to mock and why, the existing mocks to reuse, and new fixtures>

## 3. Tests for Existing Code (regression)

| Test file | Test name | What changes | Why |
| --- | --- | --- | --- |

## 4. Coverage Expectations

<what must have tests, and what stays untested, with the reason>
```

Each acceptance criterion has at least one test, and each test belongs to a step of the spec. Plan the error, edge, and boundary cases too. For an access rule, that includes a denied and a missing identity.
