# Stage 9: Finalization + PR

You, the master agent, do these steps in the main session. The session can run in another folder. So run each git command as `git -C "{WORKTREE_PATH}" ...`, and each other command as `cd "{WORKTREE_PATH}" && <command>`.

If a step fails, stop and report it. Try no workaround.

## 1. Start

Do items 1 and 3 of "Launch" in `references/stage-launch.md`. Make sure that the base branch, the push command, and the PR command of the project context are clear and fit the git remotes. If one is ambiguous, stop, and report it.

## 2. Build, test, and lint

Run the build command and then the full test command, one time each, as item 1 of "Trust but verify" in `dev-essentials:subagent-orchestration` says. If one fails, stop. Do not fix the cause here. If the project has no test command, say so in the final report.

If the project context has a lint command, run it. If it fails, run the lint fix command, if there is one, and then the tests and the lint again. If the lint still fails, stop.

## 3. Commit

A start change is a path of `startChanges` in `pipeline-state.json`. If `editedStartChanges` does not name it, or if the edited paths are unknown, it does not belong to the run. Each other change of a tracked file does.

In the `per-step` mode, create no commit. Only artifacts and the start changes that do not belong to the run can be uncommitted. If `git status` shows another change, stop, and report the files.

In the `finalization` mode:

- Stage each unstaged change of a tracked file that belongs to the run. Leave out every untracked file, because the stages already staged their new files.
- List each path that you leave out under "Not committed" in the final report, but no artifacts.
- Commit only the staged paths of the run, by the block "Commit conventions" of `references/stage-launch.md`. `git diff --cached --name-only --no-renames` lists the staged paths, with both paths of a rename. It also lists staged start changes. Leave out those that do not belong to the run.
- The body gives the reason of the change, from section 1 of `requirements.md`.
- On a resume, HEAD can already be the commit of this run. If the index holds no other change of the run, do not commit again.

## 4. Push

If the project context gives no push command, say so, and do not push. If the current branch is the default branch, do not push. Stop, and report it. Never force the push (hard stop 2 of `dev-essentials:work-modes`). If the remote branch diverged, stop, and report it.

## 5. Pull request

If the project context gives no PR command, skip this step, and report the branch.

Take the title and the body from section 1 of `requirements.md` and section 1 of `spec.md`. Follow the title rule of the repository. If the task has a URL, include it. Name no pipeline artifact.

Follow a form for the body that the project rules give. If the repository has a PR template, or gives no form for the PR body, load the skill `dev-essentials:compose-pr`. For a template, follow the rules for a template in its step "5. Generate PR Description". With no form, use the form and the writing rules of that step. In both cases, use that URL as the closing line, and keep its "Length Constraints". For the size of the diff, use `git diff --stat origin/<base branch>...HEAD`. Skip its other steps, and do not save its draft file. A project rule that asks only for some content, such as a link, is no form.

Read the body and inspect the images and video. Remove secrets, private names and local paths from public content before any upload. Keep all evidence in the initial body, including UI comparisons, benchmark charts, data tables and reports. Pass each local attachment to the upload command.

Open the PR as the PR creation entry says:

- A shell command: pass the base branch, the title, and the body with its options. Write a long body to a file outside the repository first.
- `GitHub`, or the name of a GitHub MCP tool: use the `gh pr create` recipe of `dev-essentials:github-conventions`.
  - `owner` and `repo` come from the PR creation entry, or else from the project of a Task Provider on GitHub Issues. The user wrote both. Name the source in the final report. If neither names a repository, open no PR. Never take it from a remote, the task URL, or the session. Stop, and report the pushed branch.
  - `head` is the current branch. If the PR creation entry names a fork owner, pass `<fork owner>:<branch>`. Take the fork owner only from that entry. Without a fork owner, pass the bare branch.

If GitHub rejects the body as too long, keep the full draft for the evidence page and open the PR with the summary, result and issue lines.

After a new PR on GitHub, do the steps of `../github-conventions/references/pull-request-fields.md` (from the base folder of this skill). Take `owner`, `repo`, and the number from the URL of the new PR. A GitHub issue in the task URL is the issue of these steps.

After the fields, do the steps of the section "The evidence page" in `../github-conventions/references/pull-request-artifacts.md`. Evidence that stays in the body does not stop the run.

If the provider has a call that links the PR to the tracking item, make it. A failed field or a failed link does not stop the run. Name it in the final report.
