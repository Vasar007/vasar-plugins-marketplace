# Setup (Step 0)

With `--dry-run`, only read. Create no worktree and no branch, switch no branch, run no Pre-build command, and write no file. Where a rule below stops, report the result instead. Then report the plan: the branch, the worktree path (existing or planned), the start changes, the Pre-build command, `{COMMIT_MODE}`, the task provider, and the planned task comments. End the run.

## Project context

Resolve the project context before any task lookup. Take each field from the first source that has it:

1. `<repo-root>/.claude/feature-pipeline-context.md`. The starter file for it is `project-context.template.md` in the skill folder.
2. `AGENTS.md`, `CLAUDE.md`, and `.claude/CLAUDE.md` of the repository, each one that exists, with the files that they import with `@`. If two files give different values for one field, ask the user. Log each value that you take from these files.
3. The user, with `AskUserQuestion`, for each required field that is still missing.

Required fields:

- Worktree: the branch template and its variables (not with `--no-worktree`)
- Repository: the type (git), the base branch, and the solution or root path
- Commands: build, test, push, and PR creation. "None" is a valid value for push and PR creation. The PR creation entry can name the repository of the PR and the owner of a fork. Do not ask for the fork owner.
- Key Conventions

Every other field of the template is optional. Never ask for the Task Provider: without it, every task is a plain request. `{ARTIFACTS_DIR}` is the value of Artifacts Directory, or `tasks`.

If the context file exists, offer at the end of the run to add the answers of the user to it.

## Task

Take only the flags of this skill, and only from the end of `$ARGUMENTS`. Text before them that looks like a flag belongs to the request. Use the first of these cases that fits:

- Resume of a request: the task starts with `req-` and has no space. Set `taskSource` to `request`, and read the `task-context.md` of that run. If the file does not exist, stop, and report it.
- New request: every other task with a space, and every other task without a Task Provider in the project context. Set `taskSource` to `request`. The task ID is `req-<slug>`, with a slug of 2 to 5 kebab-case words and at most 40 characters. If the artifact folder or a local or remote branch of the slug exists, add `-2`, `-3`, and so on. Report the task ID.
- Task ID: every other task. Set `taskSource` to `provider`. Fetch the title, the description, the labels, the priority, the branch metadata, and the comments. For GitHub Issues, use `dev-essentials:github-conventions`. For another provider, use the tools of its MCP server. If you cannot read the task or post a comment to it, stop at once. For a failed MCP server, see the block `<safeguards>` in `stage-launch.md` first.

## Branch and worktree

If the task metadata names a branch, use that name. Else render the branch template. For a request, `{task-id}` is `req-<slug>`, and `{slug}` is the slug.

By default, the worktree is `<repo-root>/.claude/worktrees/<branch-name>/`. If it exists, log "resuming existing worktree". Else tell the user the path, the branch (new, local, or remote), and the base branch. Then run Workflow A of `dev-essentials:git-worktree-management` in pipeline mode. Pass the path, the branch, and the base branch of the project context, which replaces `origin/HEAD` in its Step 2. The start of the pipeline approved this worktree, so its Step 3 does not ask. Do not create the worktree by hand, because Workflow A also does the bootstrap.

With `--no-worktree`, `{WORKTREE_PATH}` is the current working directory. Find the default branch with `git symbolic-ref --quiet --short refs/remotes/origin/HEAD`, or else with `git ls-remote --symref origin HEAD`. If both give no name, treat `main` and `master` as the default branch. If HEAD is on another branch than the default and the base branch, use that branch as it is.

Do not commit on a detached HEAD, on the default branch, or on the base branch:

- Outside the full mode, stop. Ask the user for a branch name, or for an explicit yes to work on the current branch.
- In the full mode, run `git switch -c <branch-name>` with the resolved branch name, and log it. If that branch exists, switch with `-C` only if `git rev-list HEAD..<branch-name>` prints nothing. Else stop, and report it.

`{WORKTREE_PATH}` is absolute. Use it as the project root for every later command, file operation, and prompt.

Record the start changes, which are the paths that the user changed before the run: `git -C "{WORKTREE_PATH}" -c core.quotePath=false status --porcelain --untracked-files=all`. Keep both paths of a rename. No stage commits such a path, unless a stage edits that file. Then the whole file goes into the commit, and the final report names it.

If the project context has a Pre-build command, run it. If it fails, stop at once.

## State and commit mode

Do these steps in this order:

1. If `pipeline-state.json` exists, this run is a resume. Read it, and do the interruption check of `checkpoint-protocol.md`. Else create it with the values of this run, also the task source, the branch, and the start changes.
2. Resolve `{COMMIT_MODE}`: the `--commit-mode` of this invocation, else the recorded `commitMode`, else `finalization`. Do the mode-change check of `checkpoint-protocol.md` before you write a changed value. Record the resolved value, and log a change.
3. Unless this run resumes a request, write `task-context.md`.

## Task context file

The doc candidates are the files of the repository that mention the task ID. For a request, the title is the first sentence with at most 80 characters, and the description is the request word for word. Use "none" for each value that does not exist.

```markdown
# Task Context

- **Task ID:** TASK-123
- **Source:** provider (or "request")
- **Provider Record ID:** 12345
- **Title:** <title>
- **Priority:** <priority>
- **Labels:** <labels>
- **URL:** <provider URL>
- **Branch:** <resolved branch name>

## Description

<full task description, word for word>

## Attachments

<title and URL of each attachment>

## Doc Candidates

<repo-relative paths, or none>
```
