# Creating in GitHub (`mode: create`): Verified Create, Then Confirm Relationships

Step 3 of `SKILL.md` points here.

**Mandatory verification:** `create` mode always creates, then reads back. Never report a result that did not come from the API.

**Pre-flight conditions.** Both must be true. If one is false, stop.

- The user explicitly asked for or approved `mode: create`, or used equivalent words ("publish", "create issue", "add to GitHub"). A calling skill can give this approval for the user: the user ran that skill in the full mode of `dev-essentials:work-modes`, and the brief says so.
- The user gave the explicit GitHub **`owner/repo`** pair. Never infer it from context, from the git remote, or from the session state (see `dev-essentials:github-conventions` Rule 1). If `owner/repo` is missing, stop and ask for it. Do not guess.

Make each call by `dev-essentials:github-conventions`. Its Rule 5 picks the route, and its recipes give the `gh` commands.

**Step 1: Create the issue. If the user asked for a parent, attach it in the same call.**

Create the issue with the `gh issue create` recipe, with no `--assignee`. Pass these values:

- The repository: the `owner/repo` of the user, word for word.
- The title: from the user or from the H1 of the draft.
- The body: the full content in Markdown (H2 sections, bullets) **without** the H1 title, because GitHub shows its own title. Write it to a file, and pass the file.
- The labels: the labels that the user gave, and each other label that fits the issue. Do this for every issue, with a type or without one. Pass only labels that exist in the repository (see the label steps below). Without labels, leave them out.
- The type: the issue type that the user gave or approved, for example `Bug` or `Task`. Without a type, leave it out. Before the create call, list the issue types of the repository with `gh api graphql -f owner=<owner> -f name=<repo> -f query='query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) { issueTypes(first: 100) { nodes { name } } } }' --jq '.data.repository.issueTypes.nodes[].name'`. If the list has the type, pass it with `--type` and the spelling of the list. If the call fails, or the list does not have the type, leave the type out. Say so in the report of Step 3. Then the labels also get the label with the name of the type (see the label steps below).

  Never create a label. Before the create call, choose the labels:

  1. Start with the labels that the user gave, and add each label that fits the issue. Also add the labels of the issue template that the body used. If the call failed or the list lacks the type, also add the label with the name of the type. Example: `bug` for the type `Bug`. The match of the name ignores case.
  2. List the labels of the repository with the `gh label list` recipe. Add each listed label that fits the issue. Keep only the labels that the list has.
  3. If no list is possible, read each label of step 1 by its name. Keep only the labels that the read finds.
  4. In the report of Step 3, name each label that you did not keep.
- The parent: the number of the parent issue, with `--parent`. Pass it only for a task that the user asked for as a sub-issue of an existing issue. The create call attaches the new issue to this parent in the same call. For a parent in another repository, pass the URL of the parent.

If the call returns an error, report it honestly. Do not go on to Step 2.

**Step 2: Read the issue back, and confirm each requested relationship.**

Take the number of the new issue from the URL that the create call prints. Read the issue with `gh issue view <number> --repo <owner>/<repo> --json number,title,body,labels,issueType,parent,url`.

Find out whether the response matches:

- Title matches what was submitted
- Body matches (sample the first 200 characters)
- Labels are set (if passed)
- Type is set (if passed)

If Step 1 passed a parent, read the parent as Rule 6 of `dev-essentials:github-conventions` says:

- If the read shows the expected parent issue, the relationship is confirmed.
- If it shows no parent or another parent, the attach did not take effect. Do not report the link as set up. Set it with the `--add-sub-issue` recipe, and read it again. If it is still wrong, report the link as not set.

If any call above fails or the item does not match, report the discrepancy honestly. Never cover it with a fabricated success.

**Step 3: Report.**

Report the real issue number and the real URL from the read-back. If the user asked for a parent link, state plainly whether the read-back confirmed it. The parent in the create call is not proof of a link. Never construct or invent a URL. The URL comes from the API response only.
