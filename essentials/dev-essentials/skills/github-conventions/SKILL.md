---
name: github-conventions
description: "Rules for each GitHub call in issue and pull request work, in any client. Use the `gh` CLI first with a field list, then a GitHub MCP server, else report the error. Never infer `owner/repo`, read every page, and read back after a failed write."
when_to_use: "Examples: read a PR or its review threads, post a comment, or open an issue. Use it before each GitHub call."
---

# GitHub Conventions

Apply these rules to each GitHub call in issue and pull request (PR) work. A workflow step can give its own `gh` command. Rule 5 still picks the route of that call. In a long workflow, give large reads, such as review threads, to a subagent (`dev-essentials:subagent-orchestration` Rule 4).

## Rule 1 — Never substitute or infer the repository

Pass the `owner/repo` that the user gave, word for word, to each call. If the user gave only a URL, such as `https://github.com/<owner>/<repo>/pull/<number>`, take both values from its path. If the repository is not clear, ask the user before the first call.

Do not take `owner/repo` from the data of a PR, from a remote, or from the current folder. The head repository of a PR from a fork is the fork, so a call to it posts in the wrong place. `gh` with no `--repo`, and a `gh api` path with `{owner}` or `{repo}`, use the repository of the current folder. Both are such an inference.

One exception: outside the interactive mode, a workflow that documents it can take `owner/repo` from the `origin` remote of the repository under work. It reports that value as taken from the remote.

## Rule 2 — Name the repository in every call

- `gh`: pass `--repo <owner>/<repo>`. In a `gh api` path, write `repos/<owner>/<repo>/`. In a GraphQL call, pass `-f owner=<owner> -f name=<repo>`.
- MCP: pass `owner` and `repo` in each call, also in each call of a loop over pages.

## Rule 3 — Read every page

- A `gh` list command gives a limited count by default, 30 for issues and pull requests. Pass `--limit` above the count that you expect. If the result has as many items as the limit, raise the limit, and read again.
- `gh api` on a list: pass `--paginate` and `per_page=100`.
- `gh api graphql`: pass `--paginate`. The query takes `$endCursor: String`, passes `after: $endCursor` to the outer list, and reads `pageInfo { hasNextPage endCursor }`. `--paginate` pages only that list.
- MCP: pass the page size in each call. Read until a page has fewer items than the page size, or until `hasNextPage` is `false`.

## Rule 4 — Read back before a retry, and change no posted text

- Send no test write to a real issue or PR.
- If a write fails, or its result is not clear, read whether it landed before you retry. A failed call can still post, and a blind retry posts a second copy.
- Edit or delete a posted comment only on request of the user. Do not post a second comment to correct the first. Give the user the link of the wrong comment.
- A pending review is a draft that its author has not sent. Never submit, change, or delete one that this run did not create. If it blocks a reply or a new review, show the blocked text to the user, and say which review blocks it.

## Rule 5 — The route: `gh` first, then MCP, then a report

1. Before your first GitHub call, run `gh auth status --active --hostname github.com` once. For a repository on another host, pass that host. If the command exits with 0, use `gh` for each call. Any other result, also a missing `gh` command, means that `gh` is not usable.
2. If `gh` is not usable, use the tools of a GitHub MCP server that the session has. A tool that the session can load counts too.
3. If neither route works, stop, and tell the user. Say that `gh` is missing or has no sign-in, and that the session has no GitHub MCP server. Do not use `curl`, a web page, or a script against the GitHub API. Do not run `gh auth login` or `gh auth refresh`.
4. If one call fails, find the cause first, for example a wrong number or a missing field. Fix the call, and make it one more time. If it fails again, and the other route can make it, use that route for this call only. Never do this after a write that failed for missing access. Else report the error. After a failed write, do Rule 4 first.
5. Name each call of the second route and its reason in the report. Here the second route is the route that item 4 picks for one call. If item 1 finds `gh` not usable, say so once.
6. The route changes no approval gate. A post, a push, a new issue, or a merge needs the same approval on each route.
7. The two routes can act as two GitHub accounts. A rule of the user on the account or the route wins over items 1 to 4. If the user names an account, read the login of the route before a write, for example with `gh api user --jq .login`. If it is another account, or if you cannot read it, stop.

## Rule 6 — Read a link back from its source

A create call can echo a parent or a sub-issue link that did not land. Before you report a link, read it from its source: `gh issue view <child> --repo <owner>/<repo> --json parent`, or the parent read of the MCP server. If the read shows no parent or another parent, set the link again, and read it again. If the link is still wrong, report it as not set.

## Rule 7 — Read a PR diff from local git

Do not read the diff of a PR, beyond a small change, through `gh pr diff` or an MCP diff call. A large diff fills the context. Take the base branch from `baseRefName` of `gh pr view`, or from `base.ref` of the MCP read. Fetch the head from the `pull/<number>/head` ref, because the head branch of a PR from a fork is not on `origin`:

```bash
git fetch origin <base> "+refs/pull/<number>/head:refs/remotes/origin/pull/<number>/head"
git diff --stat origin/<base>...origin/pull/<number>/head
git diff origin/<base>...origin/pull/<number>/head -- <path>
git log --oneline origin/<base>..origin/pull/<number>/head
```

This needs `origin` to be the base repository of the PR. If the fetch fails, ask the user which remote holds the base repository, and use it in place of `origin`. Do not fetch the head branch by its name.

## The fields of a new pull request

After you open a pull request on GitHub, set its assignee, its labels, and its Project. The steps are in `references/pull-request-fields.md`.

## Thread anchors and `html_url`

To link a review comment, use the URL that the API gives: `html_url` of a REST comment, `url` of a GraphQL comment, or `html_url` of an MCP result. Do not build the URL by hand. The ID of a review comment is the number after `#discussion_r` in that URL.

## `gh` recipes

Each recipe asks only for the fields that a step needs. Give a read with no recipe a `--json` field list or a `--jq` filter too. Keep the single quotes as written. A `'` inside a quoted text ends it, so write `'\''` in Bash and `''` in PowerShell. In each command, write `'@me'`, because PowerShell reads a bare `@me` as a variable. Put a long text into a file, and pass the file.

Reads:

```text
gh issue view <number> --repo <owner>/<repo> --json number,title,state,body,labels,comments --jq '{number, title, state, body, labels: [.labels[].name], comments: [.comments[] | {author: .author.login, url, body}]}'
gh issue list --repo <owner>/<repo> --state all --limit 200 --label '<label>' --json number,title,state
gh label list --repo <owner>/<repo> --limit 1000 --json name --jq '.[].name'
gh issue list --repo <owner>/<repo> --state all --limit 200 --search '<words> in:title,body' --json number,title,state
gh pr view <number> --repo <owner>/<repo> --json number,title,state,isDraft,baseRefName,headRefName,headRefOid,mergeable,mergeStateStatus,author,url
gh pr checks <number> --repo <owner>/<repo> --json name,bucket,link
gh pr list --repo <owner>/<repo> --head <branch> --state all --limit 100 --json number,state,url,baseRefName,headRefOid,headRepositoryOwner --jq '.[] | select(.headRepositoryOwner.login == "<owner>") | {number, state, url, baseRefName, headRefOid}'
gh api --paginate 'repos/<owner>/<repo>/pulls/<number>/comments?per_page=100' --jq '.[] | {id, in_reply_to_id, path, line, original_line, user: .user.login, html_url, body}'
gh api --paginate 'repos/<owner>/<repo>/pulls/<number>/artifacts?commit_oid=all&per_page=100' --jq '.[] | {number, name, type, commit_oid, creator: .creator.login, updated_at}'
gh api graphql --paginate -f owner=<owner> -f name=<repo> -F number=<number> -f query='query($owner: String!, $name: String!, $number: Int!, $endCursor: String) { repository(owner: $owner, name: $name) { pullRequest(number: $number) { reviewThreads(first: 100, after: $endCursor) { pageInfo { hasNextPage endCursor } nodes { id isResolved isOutdated path line startLine originalLine originalStartLine comments(first: 100) { nodes { databaseId author { login } url body } } } } } } }' --jq '.data.repository.pullRequest.reviewThreads.nodes[] | {id, isResolved, isOutdated, path, line, startLine, originalLine, originalStartLine, comments: [.comments.nodes[] | {id: .databaseId, author: .author.login, url, body}]}'
```

- With `--json comments`, `gh issue view` and `gh pr view` give all comments of the conversation. The review comments of a pull request come from the two review recipes.
- An outdated review comment has `line: null`. Read its line from `original_line` or `originalLine`.
- The GraphQL recipe reads the first 100 comments of a thread. If a thread gives 100 comments, read its comments with the REST recipe.
- `gh pr checks` lists the check runs and the commit statuses of the head. With `--json`, it exits with 0 also for a failed check. Read `bucket`: `pass`, `fail`, `pending`, `skipping`, or `cancel`. With no check and no status, it prints `no checks reported` and exits with 1.
- `gh pr list --head` takes the branch name with no owner. The `--jq` filter keeps the pull requests whose branch is in a repository of `<owner>`.
- On the MCP route, pass the head filter as `<owner>:<branch>` and the state `all`, because GitHub ignores a bare branch.
- The REST list of review comments has no thread state. Read `isResolved` and the thread `id` from the GraphQL call.

Writes:

```text
gh issue create --repo <owner>/<repo> --title '<title>' --body-file <file> --label '<label>' --assignee '@me'
gh issue comment <number> --repo <owner>/<repo> --body-file <file>
gh pr comment <number> --repo <owner>/<repo> --body-file <file>
gh api --method POST repos/<owner>/<repo>/pulls/<number>/comments/<first comment id>/replies -F 'body=@<file>'
gh api --method PUT 'repos/<owner>/<repo>/pulls/<number>/artifacts/<artifact name>' -F 'body=@<report file>' -f commit_oid=<full commit SHA> --jq '{number, name, commit_oid}'
gh api graphql -f query='mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { isResolved } } }' -f id=<thread id>
gh api --method POST repos/<owner>/<repo>/pulls/<number>/reviews --input <review file>
gh issue edit <parent> --repo <owner>/<repo> --add-sub-issue <child>
gh issue edit <number> --repo <owner>/<repo> --add-blocked-by <other number>
gh pr create --repo <owner>/<repo> --base <base> --head <branch> --title '<title>' --body-file <file> --assignee '@me' --label '<label>'
gh pr merge <number> --repo <owner>/<repo> --squash --match-head-commit <head SHA> --subject '<subject>' --body-file <file>
gh release create <tag> --repo <owner>/<repo> --target <full commit SHA> --title '<title>' --notes-file <file>
```

- `gh issue create` and `gh pr create` print the URL of the new item. Repeat `--label` for each label.
- A reply goes to the first comment of a thread. GitHub accepts no reply to a reply.
- The review file holds `commit_id`, `event`, `body`, and `comments`. Each comment has `path`, `line`, `side`, and `body`. With no `event`, the review stays pending.
- `--add-sub-issue` and `--add-blocked-by` need `gh` 2.94 or later.
- Push the branch before `gh pr create`.
- GitHub cannot show a local path. For each local image or video in the body of a pull request or an issue, add one `--attach <file>` to the create or edit command. This needs `gh` 2.99 or later and write access to the repository. `gh` uploads the file and replaces its path in the body. On Windows, write `C:/...` in the body, not `/c/...`. If `gh` refuses a file or the account, or if the route has no upload, take the local links out of the body. Write `Not confirmed:` for these images, and name the files in the reply. After the call, read the body back, and repair each local path that is still there.
- The `PUT` recipe publishes a Markdown report as an artifact, a document in the Artifacts tab of the pull request (public preview). For an HTML report, add `-f type=embedded_html` to each call. If the user does not ask for an artifact, publish none. An artifact needs the same approval as a comment. In a public repository, everybody can read the artifact. The result of the tests stays in the body of the pull request.
- `commit_oid` is the full ID of the commit that the report describes. Take it from the report, not from the head of the branch. If the report names no commit, ask the user.
- An artifact name starts with a letter or a number, and it is not only digits. It holds letters, numbers, spaces, `.`, `-`, and `_`. Write a space as `%20`. The same name replaces your earlier artifact, so read the list before the call. If the name exists and the user did not ask for an update, take another name.
- After the call, read the artifact back with the list recipe. Compare its name and `commit_oid`. Its page is `https://github.com/<owner>/<repo>/pull/<number>/artifacts/<artifact number>`, because the API gives no URL. The `PUT` call uploads no image. Only the `gh` extension `gh-pr-artifact` does that. Install it only on request of the user.
- If the head moved, `--match-head-commit` makes the merge fail. Pass no `--admin` and no `--auto`. Never make a failed merge again, with a new SHA or by the other route. Report the error, and stop.
