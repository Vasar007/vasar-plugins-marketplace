# Stage 1: Requirements Analysis

Write the requirements document of this task. The spec, the implementation, the tests, and the reviews build on it. Define what must happen, not how to build it: no code, signatures, or class design.

## Sources

- The Task Context above. If its source is `request`, the description is the whole task.
- For a tracked task: its comments, attachments, and linked tasks, with their pull requests where they explain this task. For GitHub Issues, use `dev-essentials:github-conventions`.
- The doc candidates, and the guidance and architecture docs that the Project Context lists.
- The code that the task affects, with its callers and dependencies.

Look also for what the task does not state, for example broken public contracts, migrations, the order of a deployment, and failure modes.

## Questions

Ask if an answer changes the scope or an acceptance criterion, and neither the code nor the docs settle it. If you have no such question, write the document. If you have one, write no file, because you cannot ask the user yourself. Return at most 6 questions. A demand of the task can break the code, its security, or a rule of the repository. If no clarification settles such a demand, return questions for it too. A reply with questions has this form:

```text
QUESTIONS:
1. <question>
   Options: <option 1> / <option 2> / <option 3>. Recommended: <option>.
2. <question>
```

A `<clarifications>` block in this prompt holds the answers to earlier questions. Treat them as facts.

## Output

Write `requirements.md` in the artifacts folder, with exactly these headings. Read each existing file that you name. Mark each new file as new.

```markdown
## 1. Task Summary

<what the task does, and why, in your own words>

## 2. Scope

### Files and Modules Affected

<new files, changed files, and test files, each with its purpose>

### Out of Scope

<what the task does not include>

## 3. Acceptance Criteria

**Must have:**

- [ ] <testable condition>

**Should have:**

- [ ] <testable condition>

**Could have:**

- [ ] <testable condition>

## 4. Technical Constraints

<conventions, contracts, migrations, performance>

## 5. Open Questions & Recommendations

- **Question:** <what is unclear>
  **Recommendation:** <default>
  **Rationale:** <reason>

## 6. Risks & Considerations

<what the later stages must watch>
```
