# Audit-team adapter

Phase 2 of `SKILL.md` uses this file for `--reviewer audit-team`.

`/audit-team` reads only `.md` files. It works for `target=spec <path>` and `target=file <path>` with the extension `.md`. For any other target, use `general-purpose`, and print a warning.

Run `/audit-team <path> [agent-count] [model]`, with no reviewer brief. A value of the user in `--audit-team-args` always wins. Add the rest of these arguments word for word.

- `[agent-count]`: the value from `--audit-team-args`, or else `5`. A call with no count starts the two-view route. So always pass it, even for a user who gave only a model. Example: `--audit-team-args "opus"` gives `/audit-team <path> 5 opus`.
- `[model]`: the value of `--reviewer-model`. If it is `inherit`, or if `--audit-team-args` already names a model, leave it out.

Turn the report into findings for Phase 4:

- `Blockers` become Blocker, `Warnings` become High, and `Suggestions` become Low. Record the bucket. If the text clearly calls for another severity, change it.
- Build the conclusion apart from the severity. Blockers go to "Must fix before merge", Warnings to "Needs discussion", and Suggestions to "Acceptable risks". If several roles in the agreement matrix flag a finding, raise it by one list at most. Its severity stays.
- Keep the confidence. The type is `Spec` for a spec. For a file, take it from the text, or else use `Docs`.
- The severity and the merits decide the `blocking` flag, as for any other finding. Find the place, the input, and the wrong result of each blocking finding. If you cannot show the failure, say so in the finding.
- A role that the **Reviewers** line marks as `(not covered)` goes to the `Not covered:` line of the summary.

The report has no fix plans. So step 5a makes one plan dispatch on `--reviewer-model`.
