# Checkpoint protocol

## Schema

`{ARTIFACTS_DIR}/{TASK_ID}/pipeline-state.json`:

```json
{
  "taskId": "TASK-123",
  "taskSource": "provider",
  "worktree": "feature/task-123",
  "noWorktree": false,
  "stage": null,
  "completed": [],
  "taskComments": {
    "analysisPostedAt": null,
    "analysisCommentId": null,
    "preFinalizationPostedAt": null,
    "preFinalizationCommentId": null
  },
  "buildGate": {
    "result": null,
    "attempts": 0
  },
  "pr": null,
  "models": {},
  "stageStartSha": {},
  "planArtifact": null,
  "commitMode": "finalization",
  "startChanges": [],
  "failed": null,
  "startedAt": "2026-03-01T11:00:00Z",
  "updatedAt": "2026-03-01T11:30:00Z"
}
```

- `taskSource`: `"provider"` or `"request"`. A resume never changes it.
- `worktree`: the branch name.
- `stage`, `completed`: stage keys. `completed` holds whole stages only.
- `pr`: after Step 9 created a PR, `{ "number": <int>, "url": "<string>", "owner": "<string>", "repo": "<string>" }`. Else `null`.
- `models`: `{"<stage>": "<model>"}` for each stage that a subagent runs.
- `stageStartSha`: `{"<stage>": "<sha>"}`, the HEAD at the launch of each stage that can commit.
- `planArtifact`: `{ "path": "<repo-relative path>", "status": "rendered" | "failed" | "skipped" }`.
- `startChanges`: the paths that the user changed before the run. A resume keeps the recorded list.

Two optional keys are not in the schema. `autoFixRound` is `true` after the first fix round. `editedStartChanges` lists the paths of `startChanges` that a stage edited. A new run writes `[]` for it. Without `autoFixRound`, no fix round ran. Without `editedStartChanges`, the edited paths are unknown.

After each write, and on a resume, parse the file. If it is not valid JSON, stop at once. Stop also for an unknown stage name, a missing schema key, or a value of the wrong type. An older file can lack `taskSource`, `pr`, `models`, `stageStartSha`, `planArtifact`, `commitMode`, or `startChanges`. Such a key takes the value that the schema above shows.

## Updates and resume

- Update the file after each stage, each gate result, and each posted comment.
- A resume starts at the first stage that is not in `completed`. `--start-from=<stage>` overrides this point. `--skip=<stage>` removes a stage from the plan.
- When a stage runs again, first remove it and the later stages that depend on its result from `completed`. After `spec`, that includes `plan-artifact`. A fix round removes only the stages that its steps in `stage-launch.md` name. Remove the `stageStartSha` entry of each removed stage in the same write. For `implementation`, also set `buildGate.result` to `null`.
- When `requirements` or `spec` runs again, clear the checkpoints of both task comments. When a stage from `implementation` to `security-review` runs again, clear only the checkpoint of Task Comment #2. A new try of `finalization` clears none, because the comment is already posted.
- If a resume starts at `implementation` and no fix round ran, do Human Approve #1 first, unless the user approved it in this session.
- If `analysisPostedAt` is missing before Step 3 or a later stage, Task Comment #1 is due. The gate table gives its time for each mode.
- If `buildGate.result` is not `pass` or `pass-after-retry`, run the Build Gate before Step 4 or a later stage.
- Before Step 9, show Human Approve #2 in each mode that stops there, also on a resume. A posted Task Comment #2 is no approval. If the user approved it in this session and no stage ran after that, do not show it again.

## Interruption check (resume)

Do this check right after the load, before any write. For each stage that can commit, is not in `completed`, and has a `stageStartSha` entry, compare that entry with `git rev-parse HEAD`. If they differ, the stage stopped after a commit. Stop and report. Never start such a stage from scratch, because it can commit the same work twice.

Ask the user which option to take before the resume:

1. Discard the commits: reset HEAD to the recorded SHA, and resume with `--start-from=<stage>`.
2. Keep the commits: add the stage to `completed`, or set its `stageStartSha` entry to the new HEAD. Then resume with `--start-from=<stage>`. For `finalization`, only set the SHA, because a completed stage skips the push and the PR.

## Mode-change check

This check is for a change of the recorded `commitMode` from `per-step` to `finalization`. If a stage that can commit is in `completed`, stop and report. Write nothing. The branch can already hold commits, and this mode promises one commit for the run. Each other change is allowed.

Ask the user which option to take before the resume:

1. Resume with `--commit-mode=per-step`.
2. Reset the branch to the state before the commits of the run. Then delete `pipeline-state.json`, or remove the stages that can commit from `completed` and `stageStartSha`.
