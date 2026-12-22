# Deep fix

Only the user selects this path. Decline it with a one-line reason in any of these cases. Keep the normal handling of each thread.

- `dry-run`, `no-edit`, `strict` or `no-commit` applies. The flag `no-reply` alone permits this path.
- `dev-essentials:research-implement-review-report` is unavailable.
- The thread fails trust, scope or a filter. The fix must stay inside the files and areas of the PR diff.
- The state is `unconfirmed-commit-claim`, `pr-commit-no-reply`, `cured` or `already-assessed` without fresh work. Never reopen settled work.
- The action is discussion, tracking, a question, a note or untagged text. Automated findings need `valid` or `valid-but-narrow`.

No size threshold applies. Honor any draft-first request.

## Run in the main session

After the other commits, get the absolute checkout root with `git rev-parse --show-toplevel`.
There, require `git rev-parse --abbrev-ref HEAD` to match `headRefName`. On failure or mismatch, stop and ask before any switch or creation.

Record HEAD. Run `dev-essentials:research-implement-review-report` for this thread only in the existing worktree.
Pass the absolute path, branch, `--base=<baseRefName>`, `--commit-mode=single`, `--rounds=<deep-fix-rounds>` and the current `--mode`.
Keep its interactive plan sign-off and partial-mode questions on open decisions.
Require `dev-essentials:review-loop` to review only `target=diff <recorded-HEAD>..HEAD`.
Use the [commit format](../SKILL.md#commit-fixes). Allow no unrelated commits before the squash. Never override a squash base stop.
Never stage or commit research, plan or report files. Keep their paths out of replies and commit messages.
Tell the workflow to skip Phase 5 (Finish). Only the main session can publish the batch and push.

## Outcomes

Require the stop verdict, round count, deferred findings and any squash SHA. Report them in the cycle log.

- On `stop-blocked`, do not squash. Keep the round commits. On any open blocking finding, including deferred findings, stop even at `stop-max-rounds`.
  A finding blocks for `blocking: true` or severity Blocker, Critical or High.
  In either case, cancel the entire batch and push. Post nothing, even drafts. Resolve nothing. Ask the user.
  A later go-ahead cannot revive this cycle. Explain any red commits or missing review coverage.
  End the log with `deep-fix - blocked (<reason>, not pushed)` instead of push state.
  Offer a fix forward or an approved reset of only this unpushed work to the recorded HEAD. Require a new invocation after recovery.
- On green `stop-clean`, report `deep-fix (<N> rounds, clean)`. Queue the normal fix reply with the squash SHA, research, plan and review round count.
  Apply the normal resolve rule.
- On green `stop-max-rounds` without blockers, report `deep-fix - open findings`. Queue the same fix details without claiming a clean review.
  End with `Open findings remain. Leaving this thread open: <one or two lines>.`
  Set `openFindingsMarker` and never resolve this thread, even after a later push.
