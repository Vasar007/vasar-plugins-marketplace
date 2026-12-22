# Cleanup (Step 10)

Do the steps in order. The artifacts and the worktree are live until the PR is merged, because the review rounds use them.

## 1. Find the PR status

- Step 9b merged the PR in this run, or found it merged: the PR is merged. Skip the lookup.
- `pr` in `pipeline-state.json` is `null`: no PR exists. Skip the lookup.
- Else read the state of the PR again with the `gh pr view` recipe of `dev-essentials:github-conventions` and the fields of `pr`. If the read fails on each route, stop and ask the user: `GitHub PR lookup failed; should I proceed with cleanup based on the cached state, or wait?` In the full mode, do not ask. Skip the archive and the worktree removal, and report the failed lookup.

With a PR, the archive and the removal each need one of these: the PR is merged, or the user explicitly asks for that action now.

## 2. Archive the task logs (gated)

If the run has a PR that does not pass the rule of step 1, leave the files in place. Report that the archive waits for the PR. Else archive them.

The archive folder is `Pipeline/{TASK_ID}/` in the notes folder of the branch of the task. Read `../../references/notes-root.md` (from the base folder of this skill) to find the notes folder. The notes folder can be inside the repository. Use the folder in the main worktree, because the removal of a linked worktree deletes the files in it. The main worktree is the first path of `git -C "{WORKTREE_PATH}" worktree list`.

Copy each file of `{WORKTREE_PATH}/{ARTIFACTS_DIR}/{TASK_ID}/` into it, and overwrite a file of the same name. If a copy fails, report each file that is missing.

## 3. Without a worktree

With `--no-worktree`, skip step 4.

## 4. Remove the worktree (gated)

If the PR does not pass the rule of step 1, keep the worktree. Without a PR, remove it only on an explicit request of the user, with the user-directed override of Workflow C of `dev-essentials:git-worktree-management`.

The removal deletes the artifacts, so do step 2 before it, for each trigger. Before each worktree removal, make sure that each file of `{WORKTREE_PATH}/{ARTIFACTS_DIR}/{TASK_ID}/` is in the archive folder of step 2. If one is not, do not remove the worktree, and report it.

Remove the worktree with Workflow C of `dev-essentials:git-worktree-management`. Its script finds changes and nested repositories that plain git deletes. The merged PR or the request of the user covers its questions. **A refusal of the script is final.** Keep the worktree, and report the reason. Delete a leftover folder only as Workflow C allows.

This skill removes only the worktree of its own task. If the user asks for a cleanup of all worktrees, stop the pipeline, and hand the request to Workflow D of that skill. Touch no other worktree.

## 5. Announce the end of the run

If Step 9b merged the PR, or found it merged, first do items 3 and 6 of Step 4 of `dev-essentials:merge-pr`, in this order. Item 3 deletes the merged local branch. If a linked worktree still holds the branch after step 4 of this file, skip item 3, and report that the branch stays. Item 6 closes the KB task folder. If step 2 reported a missing file, skip item 6 too, and report it.

Report the branch or PR outcome. Say whether the worktree and the task logs stay, were removed, or were archived, with the reason and the paths. If item 6 moved the task folder, give the new path.
