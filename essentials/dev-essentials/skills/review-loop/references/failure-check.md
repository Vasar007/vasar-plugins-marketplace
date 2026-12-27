# Failure check

Phase 6 of `SKILL.md` uses this file after a failed build, test, or lint command and the Phase 7 commit of the review fixes. Do the check one time in each cycle. The result only picks the next step. It never excuses a failure.

Run the script in the folder where the command failed. It needs Python 3.8 or later, Git 2.31 or later, and Bash. Keep the sibling skill `git-worktree-management` in the same plugin. On Windows, use the Bash tool.

```bash
python3 -I "${CLAUDE_SKILL_DIR}/scripts/failure_check.py" --fix-commit <fix-commit> --command "<failed command>" --ignore "<glob>"
```

- `<fix-commit>` is the commit of the review fixes of this cycle, never a regression fix.
- `--command` is the failed command with no output filter. If more than one failed, take the first of build, tests, lint. If the tool can run only the failing tests, give that command.
- Give one `--ignore` for each kind of file that this loop wrote inside the repository, for example its reports. The glob is relative to the repository root.
- The script stops each run of the command after 280 seconds. Give the Bash call a `timeout` of 600000. For a command of more than 4 minutes, add `--timeout <seconds>`, and run the script in the background.

Act on the `VERDICT:` line. The `RUN`, `ERROR`, `TAIL`, `CHANGED`, and `MAIN WORKTREE` lines are the evidence for the summary.

| Verdict | Meaning | Next step |
|---|---|---|
| `REGRESSION` | The fixes of this cycle caused the failure. | Go back to Phase 5 with the failure and the diff of the fix commit, for one more fix. Commit it, and run Phase 6 again, with no second check. If the verdict is not APPLY or Phase 6 fails again, end with `stop-blocked`. List each open failure. |
| `SAME-AT-PARENT` | The failure is also in the code before the fixes. | Do not fix it. End with `stop-blocked`. List the command, the error, and the parent SHA. The user decides. |
| `UNCOMMITTED` | The command passes at the fix commit, so the state of the main work tree causes the failure. | Do not fix it. End with `stop-blocked`, and list the changed files. |
| `OTHER`, no verdict, exit code 2, or no `python3` | The check gives no answer. | End with `stop-blocked`, and list the evidence. |

Temporary worktrees go under `.worktrees/` in the primary checkout, even when the check starts in a linked worktree. The script uses an export if it cannot verify that location or the root `.gitignore` does not ignore the folder. It leaves ignore rules unchanged.

A run "in temporary export" has no git data. If its error shows that, for example `fatal: not a git repository`, treat `SAME-AT-PARENT` as `OTHER`.

The script removes its temporary folders. A `WARN:` line names a folder that it cannot delete. So does a `MADE` or `EXPORTED` line with no `REMOVED` line. Do not force the removal. List the path under "Leftovers".
