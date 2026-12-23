# Working across sessions

This page is for a user of the workflows of `dev-essentials`. It covers these choices:

- [How often a workflow stops to ask you](#work-modes)
- [Work in the current folder](#work-with-no-worktree)
- [Where the notes go](#where-the-notes-go)
- [One session or a new one](#one-session-or-a-new-one)

## Work modes

Add `--mode` to the request of a gated workflow.

| Mode | What it does |
| --- | --- |
| `interactive` | Stops at each gate, and you approve each step |
| `partial` (default) | Reports its plan and goes on. Asks before a push or a pull request, except with a push flag such as `--commit-push` |
| `full` | Asks nothing, and ends at its last outward step. For `process-pr-comments`, that is the pushed fixes and the posted replies. For the other workflows, that is the merge of the pull request |

Only you can pick the full mode, in your request. These events stop a run in every mode: a failed gate, a blocking question, your own instruction, a loss of data, a change of pushed history, a red default branch, and a security risk.

In `research-implement-review-report`, `implement-task` and `implement-batch`, these rules hold too:

- **A failed merge gate.** If the branch caused it, for example with a red check or a conflict, the workflow fixes it at most 2 times. Only the full mode pushes such a fix without a question.
- **You keep the merge.** Answer "push and pull request only", or forbid the merge in your request. The workflow then reports the state of the gate and never merges.
- **No GitHub repository.** The workflow opens no pull request and merges nothing.

The skill [`work-modes`](../essentials/dev-essentials/skills/work-modes/SKILL.md) holds the exact rules.

## Work with no worktree

`feature-pipeline`, `implement-task` and `implement-batch` make a git worktree for each run. To work in the current folder, add `--no-worktree`.

- On the default branch or the base branch, the full mode creates a branch first. The other modes ask.
- If a tracked file has a change, `implement-task` and `implement-batch` stop. They ask before they write to an untracked file of yours.
- If the branch holds other commits that are not on the remote base, they ask. In the full mode, they do not push.

## Where the notes go

The workflows write plans, reports, reviews and drafts into a notes folder outside the repository. The first of these that exists wins:

1. The folder in your request, for example with `--notes-dir` of `implement-task`
2. The folder that `AGENTS.md`, `CLAUDE.md` or `.claude/CLAUDE.md` of the repository names for notes
3. The task folder of the knowledge base that `KB_DIR` names
4. `~/claude-notes/<repo>/<branch>/`

The file [`notes-root.md`](../essentials/dev-essentials/references/notes-root.md) holds the exact rule. Claude Code asks before each write outside the working folders. To allow these writes, add the folder with `/add-dir` or in `permissions.additionalDirectories`.

`feature-pipeline` keeps its files in the worktree during a run. At the end, it copies them to `Pipeline/<task ID>/` in the notes folder.

## One session or a new one

- **Review comments soon after the build:** stay in the same session. Its prompt cache is still warm, so the history costs little. `/usage` shows the state of the cache.
- **Review comments after a longer pause:** save the context and start a new session, as the steps below show. A long session with a cold cache pays for its whole history again.
- **`feature-pipeline`:** always start it in a new session. It reads its issue itself and needs no history.
- **After a plugin update:** start a new session for the next workflow. In a test, a running session with the new text did not start the skill in 10 of 12 runs.

By default, the cache lasts one hour on a Claude subscription, and five minutes with an API key. See [cache lifetime](https://code.claude.com/docs/en/prompt-caching#cache-lifetime).

To continue in a new session:

1. At the end of the build, run `/dev-essentials:save-context`. `research-implement-review-report` and `implement-task` already do this.
2. Start a new session in the same folder, on the branch of the pull request.
3. Run `/dev-essentials:process-pr-comments`. It finds the saved file by its branch and keeps the decisions of the build session.

A test on 2026-11-16 compared a session of about 310000 tokens with a new one. The review comment needed a decision of the build session. Read the costs as a ratio:

| Session | Cost of a run (USD) | Score |
| --- | ---: | ---: |
| Long session, cold cache | 3.04 | 1.00 |
| Long session, warm cache | 0.82 | 1.00 |
| New session with the saved file | 0.51 | 1.00 |
| New session with no saved file | no record | 0.50 |

With no saved file, the run applied a change that the user had ruled out. `feature-pipeline` cost 5.42 to 7.60 USD in the long session and 3.21 USD in a new one, with the same score.
