---
name: compose-pr
description: Create a concise architectural PR description from the git diff and from any spec or plan of the branch.
when_to_use: "Use it for 'compose a PR description' or 'write the PR summary'. Not for an issue or a task description. Use compose-task for that."
---

# Compose a PR Description

Write a concise pull request (PR) description about the architecture of a change. Focus on **what changed and why** at a high level, not on implementation details.

This skill reads the diff with git, so it needs the Bash tool and a git repository.

## Length Constraints

- **Small changes** (1-5 files, <200 lines): Max **1000 characters**
- **Larger changes**: Max **2000 characters**

## Input

The input comes from the request of the user, or from the brief of the agent that runs this skill. It can hold extra context or instructions. Follow them, but keep the format and the length limits of this file.

The input can also name a base branch, and a spec, a plan, or a design document of the branch, as a path. It can also hold the text of a linked issue or task. Step 2 uses these items first. Do not fetch an issue. If the input gives only an issue number or a link, treat it as a number with no text (step 2).

## Workflow

The git paths below are relative to the root of the repository (`git rev-parse --show-toplevel`). A path in the notes folder is relative to the notes folder. The notes folder is the folder that `${CLAUDE_PLUGIN_ROOT}/references/notes-root.md` gives. Read that file before the first read or write in the notes folder.

### 1. Analyze Git Changes

First, find the base branch. Use the first source that works:

1. If the input names the base branch, use it.
2. Run `git symbolic-ref refs/remotes/origin/HEAD`. The output is for example `refs/remotes/origin/main`. Then use `origin/main` as `<base>`.
3. If that command fails or prints nothing, run `git rev-parse --verify --quiet origin/main`, then `git rev-parse --verify --quiet origin/master`. Use the first one that succeeds.
4. If none works, stop. Do not guess. Ask for the base branch (see "When to Stop and Ask").

Then analyze changes against the base branch:

```bash
# Replace <base> with the detected branch (e.g., origin/main, origin/release/1.0/master)
git diff --stat <base>...HEAD
git diff --name-status <base>...HEAD
git log <base>...HEAD --oneline
```

Ignore ephemeral artifacts in the diff. Examples are the drafts of the spec framework, a notes folder inside the repository (`${CLAUDE_PLUGIN_ROOT}/references/notes-root.md`), and any other scratch folder. Describe only the changes to code and configuration, for example source folders, test folders, pipelines, Dockerfiles, and helm charts. Step 2 can read these artifacts for the reason of the change. They are still not components of the PR.

### 2. Find the Spec or Plan of the Branch

A spec or planning artifact tells the reason of the change and its intent.

First, get the keys of the branch:

- The branch name: `git rev-parse --abbrev-ref HEAD`.
- The slug: the last segment of the branch name without a leading number. For `user/tasks/123-add-retry`, the slug is `add-retry`.
- The issue numbers: the leading number of the last segment, for example `123`. Also each number after a closing keyword in the branch commits, for example `Fixes #123`. Run `git log <base>...HEAD --format=%B` to read the commit messages.

An artifact belongs to this branch in one of these cases:

- The input names it.
- The branch diff adds or changes it.
- Its file name or folder name holds the slug or an issue number of the branch as a whole part. A separator (`-`, `_`, `.`, `/`) or an end of the name comes before and after a whole part. For example, the number `123` matches `123-plan.md` and `plan-123.md`, but not `1234-plan.md`. The slug `ci` matches `ci-plan.md`, but not `decision-log.md`.

Look for artifacts in this order. Use each one that belongs to this branch:

1. **The input**: each path and each issue text that the input gives.
2. **The spec framework**: if the project uses a spec framework, read each of its active changes that belongs to this branch. Read all of its files, for example its proposal, its design, and its tasks. If exactly one active change exists, treat it as belonging to this branch, even if no rule above matches it. Without a matching rule, this is a guess. Name the change as a guess in your final reply. A guess ranks below each artifact that belongs to this branch by a rule. If such an artifact exists, do not use the guess in the PR description. Do not take the intent or the reason from it, and do not name it in the PR. If several exist, use only the ones that belong by the rules above. Ignore the archived changes.
3. **Plan and design files**: Markdown files in the plan folders and the notes folders of the repository. Examples are `Plans/` and `Tasks/<id>/` in the notes folder, `plans/`, `docs/plans/`, `.claude/plans/`, and `docs/design/`. These folders are often ignored by git, so list them with `find`, not only with `git diff`. If a file belongs to this branch, read it. Ignore the other files.
4. **Decision records**: architecture decision record (ADR) files that the branch diff adds or changes. Examples are `doc/adr/`, `docs/adr/`, and `docs/decisions/`. If the repository has an `.adr-dir` file, it names the folder.

Do not fetch an issue or a task from a remote system. If the input does not hold the text of an issue, the issue is not an artifact. If you found an issue number, but the input has no text for it, name the number in your final reply. If the input gives a closing line, keep it, and put it where step 5 says. Do not add another closing keyword, for example one from a commit message.

If you find several artifacts, use all of them. If they disagree about the intent, the first artifact in the order above wins. If you find no artifact, use the git diff only, and skip to step 3.

Use the artifacts together with the diff:

- The artifacts give the reason of the change and its intent.
- The diff gives what changed. Describe only the changes that the diff holds.
- If an artifact plans work that the diff does not hold, say so in the "Notes" section in one line. Do not do this for a change of the spec framework that belongs to this branch only by a guess.
- If a change of the spec framework belongs to this branch, name its ID or its name in the PR.
- Do not name the path of a plan file, a notes folder, or another scratch artifact in the PR description.

### 3. Categorize Changes

Group the files by purpose, with the folder layout of the project. Examples of groups are core logic, tests, configuration, infrastructure, and documentation.

### 4. Read Key Files

- For **new files**: Read to understand purpose.
- For **modified files**: Use `git diff` to see actual changes, not full content.
- Focus on **public APIs, interfaces, domain models**.
- Skip: test files, minor configuration changes, formatting.

### 5. Generate PR Description

First, look for a PR template of the repository. GitHub reads the file `pull_request_template.md` in the root folder, in `docs/`, and in `.github/`. It also reads each file of a `PULL_REQUEST_TEMPLATE/` folder in one of these three folders. Name each folder in the `Glob` pattern, for example `.github/*` and `.github/PULL_REQUEST_TEMPLATE/*`. Accept a file name in upper case letters too, for example `PULL_REQUEST_TEMPLATE.md`.

- If the input names a template, use it. If the input names none and you find only one template, use that one.
- If you find several templates and the input names none, use the form of this step. In your final reply, name each template, so that the user can choose one.

If you use a template:

- Use the headings of the template in their order, instead of the form of this step. Write each heading as the template writes it.
- Read each HTML comment (`<!-- ... -->`) of the template as an instruction for its section or for the whole description. Do what it says, and leave the comment out of the description. A comment that gives a rule for the PR title is no instruction for the description. Write no title, and quote the rule in your final reply (step 6).
- The writing rules below and the length limits still apply. If the template does not fit in the limit, the limit wins. Keep each heading, and make each section short.
- The **Testing** rule below applies to the section that asks for tests or for the result of a test run.
- The **UI changes** rule below applies to the section that asks for images or a video. Add no `## UI changes` heading of your own. For a diff with no visible change, keep the heading and write `No visible change.`
- If the template asks for an item that the session cannot show, do not invent it. Examples are a screenshot, a video, and the output of a command that did not run. Write `Not confirmed:` and the name of the item instead.

If the repository has no template, use this structure. Start with `## What`, `## Why`, and `## Changes`, in this order. Put no other section or title before them or between them:

```md
## What
[1-2 sentences: the task and the core of the change]

## Why
[1-2 sentences: the problem that the change solves, and what it makes better]

## Changes
- **[Component]**: [what changed - 1 line]
- **[Component]**: [what changed - 1 line]

## UI changes
[Only for a change that a person sees - see the last writing rule]

## Testing
[The tests that the diff adds or changes, and the run result - 1-2 sentences]

## Notes
[Any breaking changes, migration steps, or risks - if applicable]
```

Writing rules:

- **Why** gives the reason of the change, not a list of files. Take it from the artifacts of step 2. If no artifact gives a reason, take it from the diff and the commit messages. If a source names a gain in time, resources, or cost, name it too. Do not invent a number.
- **Omit** obvious changes, for example "updated tests to match".
- **Combine** related changes, for example "Added discount validation to the pricing service and the order model".
- **Skip** implementation details (how it works). Do not describe every file change, and do not explain code line by line.
- **Focus** on architectural impact (what capabilities changed).
- In `## Changes`, use **bullet points**, not paragraphs.
- **Testing** names only the tests that the diff adds or changes, or says that the diff changes no test. If the input gives a test command with its result line, name both. Do the same for a test run of this session after its last change of the code. Else write `Not run in this session.`, and do not say that a test passes or verifies the change. Do not run the tests only for this section.
- **Notes** names the behavior that stays the same on purpose, for a diff that changes shared code that other code calls. For example, write that the old reports keep their format while `NEW_EXPORT` is off. If the diff adds a switch that turns the change off, name the switch and its default. Name only a switch, a default, or a rollback that the diff holds. Never invent one.
- Use **technical terms**, not marketing language.
- Do not copy commit messages word for word.
- Stay within the character limits above. The limits count the content of the description. An attribution line at the end does not count.
- If the input gives a closing line for an issue, put it on its own line after the last section. Examples are `Closes #42.` and `Part of #42.`. If the session adds an attribution line, it comes last.
- **Evidence** includes every UI comparison, image, video, diagram, benchmark chart and data table, case table, detailed test result and report. Apply this rule to templates too. Keep the brief outcome, any regression and every supplied issue line in the description.
  - If the caller confirms that a page for this PR and the tested commit contains all this evidence, add `Evidence: [before and after](<verified URL>)`. A report that the caller read back the matching page and found every item there is sufficient. Keep only the result and link in the affected sections. Omit local paths, upload instructions, images, tables and charts. Go directly to step 6.
  - Otherwise include the full evidence in the draft, outside the length limits. Keep supplied details verbatim except for private data. Use the matching template section, `## UI changes` for visuals or `## Testing` for results. Draw only the charts of **Measurements**. Tell the caller to follow "The evidence page" in `../github-conventions/references/pull-request-artifacts.md` after opening the PR.

#### Only for drafts without a complete artifact page

- **Measurements** are values that the input or the branch gives for the state before and after the change. Show them as a table and a chart in `## Testing`, or in the matching section of the template. Do not measure again, and do not run the tests. Name each workload that got worse. For the chart, use a Mermaid `xychart-beta` for each metric, with a y-axis that starts at 0. Use one `bar` series, because Mermaid draws a second one over the first, and that can hide a loss. Give each workload two labels, for example `"small before"` and `"small after"`. If the largest value of a metric is more than ten times the smallest one, chart only the values after the change. Give them as percentages of the values before, with one label for each workload. Never chart an estimate or a missing value. The length limits do not count the table and the charts.
- **UI changes** is only for a diff that changes what a person sees in the product: a view, a style, the layout, the text on a screen, or an animation. For another diff, also a refactor with the same output, skip this rule. Write one line for each changed view: `- **[View]**: [what changed for the person]`. Put the images of the input in a table with the columns Before and After. For a local image or video, use its path as the link. Put a path with a space in angle brackets. In the reply, name each local file, and say that it shows only after an upload: `gh` with `--attach`, or by hand in the description. The alt text names the state, for example `![Before: the list shows 10 rows](<link>)`. Put each video link on its own line. The length limits do not count these links. Write `Not confirmed:` and name each missing image of the state before or after. If the diff changes motion, timing, or an interaction, also name a missing short video there. If the input gives no image, leave out the table. Leave the cell of a missing image empty. Evidence goes to the pull request, never into the repository.

For example outputs of a small change, a UI change, and a larger change, read [references/examples.md](references/examples.md).

### 6. Save PR Description

- Save the description as `PRs/PR-<branch>.md` in the notes folder. `<branch>` is the branch name with each `/` replaced by `-`. In a detached HEAD, use a `yyyyMMdd-HHmmss` timestamp instead. If the repo already uses a different drafts folder, for example `docs/prs/`, use that folder instead.
- The file must be valid Markdown with the `.md` extension.
- This skill writes the text only. It does not open, push, or edit the PR.
- Tell the user the file path, and show the PR description for a quick review.
- For evidence on a complete page, give only its link. For local evidence, name each file in your reply. Also name each guess and each issue number that had no text in the input.
- If you used a PR template, name its path in your final reply. If the template or the instructions file gives a form for PR titles, quote that rule too. This skill writes no title.

## When to Stop and Ask

Stop and ask in these cases. In the main session, ask the user. In a subagent, put the question in your final reply, so that the caller asks the user:

- You cannot find the base branch (step 1).
- The git diff shows **no changes** (stale branch).
- The changes span **multiple unrelated features**. Suggest that the user splits the PR.
- The changes hold **breaking changes**, but no migration is documented.
