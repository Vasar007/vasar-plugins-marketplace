# Stage 6: Documentation Update

Make the docs true again after this task. `spec.md` and `requirements.md` in the artifacts folder say what changed and why. The diff against the base branch shows it.

- Look at the guidance, architecture, and testing docs of the Project Context, and at the doc candidates of the Task Context.
- Update each statement and each reference that this task made false. Add new contracts, patterns, settings, or conventions where the docs already cover their kind.
- If the repository clearly keeps one doc for each task, update or create the doc of `{TASK_ID}`: a summary, the main decisions, and the known limits.
- If a REST API changed, update its OpenAPI spec, and run the API lint and bundle commands that the Project Context has. Never edit a generated folder by hand.

Change only documentation files, and delete none. The two review stages read the code at the same time. Leave text alone that this task did not make false. Keep the style of each file, and keep new entries short.

In the `per-step` mode, make one commit. Name the changed files in your final reply.
