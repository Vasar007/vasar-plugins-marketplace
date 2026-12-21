# When the squash script does not squash

The workflows that run `scripts/squash_task.py` read this file for each output other than `RESULT: SQUASHED` and `RESULT: ONE COMMIT`. `<worktree>` is the `--repo` path.

- `RESULT: REFUSED` (exit code 3) is the squash-base safety stop. **Stop and ask the user**, and show the `REFUSED`, `COMMIT`, `MISSING`, `CHANGED`, and `PLAN FILE` lines. Never squash across the commit of someone else. In the full mode, do not stop. Skip this squash, keep the commits as they are, and report the refusal.
- `RESULT: FAILED` (exit code 1), for example after a failed commit hook: the script put the old HEAD back. Show the `FAILED` and `OUTPUT` lines to the user, and ask. If the `RESULT` line says `NOT RESTORED`, first run `git -C "<worktree>" reset --soft <OLD HEAD>`. After a `RESTORED` line, this command changes nothing.
- An `OLD HEAD` line and no `RESULT` line: an error, for example Ctrl+C, stopped the script after it moved the branch. This output has no `OUTPUT` line, so show the last line of the error output to the user, and ask. After a `RESTORED HEAD` line, the old HEAD is back and nothing needs an undo. With no `RESTORED HEAD` line, the restore failed: show the output to the user, and give the command `git -C "<worktree>" reset --soft <OLD HEAD>`.
- If `python3` is not available, or the script exits with code 2, keep the commits as they are, and ask the user. If the output has no `RESULT` line and no `OLD HEAD` line, do the same. In the full mode, report the problem instead.
