# The Fields of a New Pull Request

Do these steps right after a workflow opens a pull request on GitHub. They set three fields of the pull request: the assignee, the labels, and the Project. Follow `dev-essentials:github-conventions` in each call.

Take `owner`, `repo`, and the number of the pull request from its URL, for example `https://github.com/<owner>/<repo>/pull/<number>`. `gh pr create` prints this URL, and the MCP create result gives it as `url`. The `id` of the create result is not the number.

Pick the route by Rule 5 of that skill. If `gh auth status --active --hostname github.com` exits with 0, use the `gh` command of each step. Else use the MCP tool that makes the same call. If no route works, name each field as not set, with the reason.

A field that the steps cannot set does not stop the run, because the pull request exists. Go on with the next step of the workflow. The report of the workflow names each field that the run did not set, with the reason.

## The labels

The labels come from the GitHub issue of the task. If the task is not a GitHub issue, the pull request gets no labels. Never create a label, and never add a label that the issue does not have.

1. Read the labels of the issue: `gh issue view <issue> --repo <owner>/<repo> --json labels --jq '.labels[].name'`, or the MCP tool that reads the labels of an issue. Pass the `owner`, the `repo`, and the number of the issue, as the task names them (Rule 1). If the run already read the issue, use the labels of that read.
2. If the issue is in the repository of the pull request, keep each label.
3. If the issue is in another repository, keep only the labels that the repository of the pull request has. List them with `gh label list --repo <owner>/<repo> --limit 1000 --json name --jq '.[].name'`, or read each label with the MCP tool. The match of a name ignores case. Pass the spelling of that repository.
4. Name each label that you did not keep in the report.
5. If a read of this section fails, fix the call, and make it one more time. If it fails again, name each label that the read did not give as not set, with the error. Then go on with the next section.

## Set the assignee and the labels

The assignee is the user that opened the pull request. For `gh`, that user is `@me`.

1. With `gh`, run `gh pr edit <number> --repo <owner>/<repo> --add-assignee '@me' --add-label '<label>'`. Repeat `--add-label` for each kept label. If no label is kept, leave it out.
2. With MCP, read the pull request, and take its `labels`, its `assignees`, and the login of its author. Then update the pull request with the MCP tool that updates an issue, with the number of the pull request. For the issues API, a pull request is an issue. The update replaces the old lists. So pass the old assignees and the author, and the old labels and the kept labels, with no repeated name. Leave out a list with no name. Do not skip this call. A read that already shows each name is no reason to skip it.
3. If the call of step 1 or step 2 fails, fix the call, and make it one more time. If it fails again, use the other route one time if it works, as Rule 5 says. Else name the assignee and the labels as not set, with the error, and skip step 4.
4. Read the pull request one more time: `gh pr view <number> --repo <owner>/<repo> --json assignees,labels --jq '{assignees: [.assignees[].login], labels: [.labels[].name]}'`, or the MCP read of step 2. If the read fails, name the assignee and the labels as unknown, with the error. Else name each assignee and each label that the read does not show as not set. Without push access to the repository, GitHub drops these changes and gives no error.

## The Project

No GitHub MCP tool lists the Projects that a repository links. So this section needs `gh`.

1. List the Projects of the repository: `gh repo view <owner>/<repo> --json projectsV2 --jq '.projectsV2.Nodes[] | [.number, .title] | @tsv'`. If `gh` is not usable, name the Project as unknown, with that reason, and skip the other steps.
2. If the list is empty, the repository has no Project. Say so in the report. This is not a field that the run failed to set.
3. If the list has more than one Project, do not choose one. Name the Project as not set, and list the titles.
4. If the list has one Project, run `gh pr edit <number> --repo <owner>/<repo> --add-project '<title>'`. The token needs the `project` scope for it.
5. If the list fails because the token lacks a scope, name the Project as unknown, with the error. The repository can have a Project that the run cannot read.
6. If another call fails, fix it, and make it one more time. If it fails again, name the Project as not set, with the error, and do not run `gh auth refresh`.

Name each call of the second route and its reason in the report, as Rule 5 says.
