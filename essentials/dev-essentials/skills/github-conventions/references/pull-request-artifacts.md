# Artifacts of a pull request

An artifact is a Markdown or HTML report in the Artifacts tab of a pull request. Each reader turns the public preview on in the feature preview menu of GitHub.

An artifact needs the same approval as a comment. In a public repository, everybody can read it. The result of the tests stays in the body of the pull request.

Read the list, and publish a report:

```text
gh api --paginate 'repos/<owner>/<repo>/pulls/<number>/artifacts?commit_oid=all&per_page=100' --jq '.[] | {number, name, type, commit_oid, creator: .creator.login, updated_at}'
gh api --method PUT 'repos/<owner>/<repo>/pulls/<number>/artifacts/<artifact name>' -F 'body=@<report file>' -f commit_oid=<full commit SHA> --jq '{number, name, commit_oid}'
```

- `commit_oid` is the full ID of the commit that the report describes. Take it from the report, or from the test run of this session. Never take the head of the branch in its place. If no source names the commit, ask the user.
- For an HTML report, add `-f type=embedded_html` to each call.
- An artifact name starts with a letter or a number, and it is not only digits. It holds letters, numbers, spaces, `.`, `-`, and `_`. Write a space as `%20`.
- The same name replaces your earlier artifact, so read the list before the call. If the name exists and the user did not ask for an update, take another name.
- After the call, read the list again. Compare the name and `commit_oid`.
- The API gives no URL. The page is `https://github.com/<owner>/<repo>/pull/<number>/artifacts/<artifact number>`.
- The call uploads no image. Only the `gh` extension `gh-pr-artifact` does that. Install it only on request of the user.
