# Stage 2b: Plan Artifact (HTML)

Render the plan as one self-contained HTML file, so that a human can review it in a browser at Human Approve #1.

Load `dev-essentials:create-html-artifact` with the `Skill` tool. Follow the section `Recipe 1 — Implementation-plan artifact` of its `references/recipes.md`, and do its "Before you finish" checks. As the prior artifact, use the newest other `*-implementation-plan.html` below `{WORKTREE_PATH}/{ARTIFACTS_DIR}/`.

Take the content from these sections, and from the Task Context for the header:

- Summary and data-flow diagram: section 2 of `spec.md`
- Tables: the criteria in section 3 of `requirements.md`, and the steps in section 4 of `spec.md`
- Detail groups and signatures: section 3 of `spec.md`
- Tests: `test-plan.md`
- Recommendation: section 1 of `spec.md`, and sections 5 and 6 of `requirements.md`

Leave out a section with no source content. Never invent content.

Write only `{WORKTREE_PATH}/{ARTIFACTS_DIR}/{TASK_ID}/{TASK_ID}-implementation-plan.html`. Change no other file, and stage nothing.

End your final reply with this line:

```text
ARTIFACT: <absolute path of the HTML file>
```
