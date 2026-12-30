# Tag actions

Use the gates in [Autonomy](../SKILL.md#autonomy). A priority tag `[PX]` such as `[P1]` sets priority only. Alone it means `[ToFix]`.
Handle P1 and P2 first without deferral. Never skip lower priorities.
Ignore `[Note]` beside another action. Apply `[OutOfScope]` before `[Repetition]`.
For the underlying action, take the first match in this order.

1. `[ToDiscuss]`
2. `[Question]`
3. `[Optional]`
4. `[Suggestion]`
5. `[ToFix]` or `[Performance]`

For a performance tag, give the measured result or state what you did not measure. Follow "Prepare replies" for the link to the chart and its data or the full fallback.

## Code changes

`[ToFix]` requires a fix, because it blocks the approval. `[Performance]` requires the same work plus an account of observable effects and what you did not measure.
Run nearby tests and benchmarks and report the results or the lack of coverage.
`[Suggestion]` and `[Optional]` never block approval. Say which kind you accepted or declined.
`[Optional]` is weaker than `[Suggestion]`. If nothing settles a larger change, decline it.

- Implement small fixes and trivial small suggestions directly, including optional ones. Small usually means one file and about 20 lines or fewer.
  Exclude public API changes, dependencies, test refactors, dependency wiring, migrations, string resources and API specs.
- Treat uncertain sizes as medium or large. For larger fixes and nontrivial suggestions, decide whether the comment or code settles the approach.
  If so, use A1. Otherwise use A2. A redesign with no precedent and several open choices needs A2. Name the approach and reason in the reply.
  For a draft, show the diff in chat. Queue a draft with the trade-off for a suggestion or a reason to keep the current optional behavior.
- `[Repetition]` extends an allowed fix to every occurrence in the PR diff only (A1).
  In interactive mode, list the sites and ask `Found N occurrences. Apply the pattern fix across all?`
  Without approval, limit work to the flagged instance under its own gates. Report the count and any remaining sites.

## No code changes

- `[Note]` or untagged text gets a chat summary only. Mark it `noted`. For a hidden request, ask whether to treat it as a suggestion or question.
- `[Question]` needs an answer from the code with a reason and a file, test or document citation. Never guess. If uncertain, ask the user.
  Outside full mode, show the draft and ask `Post this [Question] reply to T#<thread-id>? (yes / edit / skip)`
  Only a yes puts the draft in the batch. After edits ask again. On skip, mark `skipped` without posting.
  In full mode queue the answer as a regular AI reply and report it.
- `[ToDiscuss]` needs a chat summary of the concern, trade-off and proposed direction.
  Outside full mode ask whether to draft a reply or leave it to the human. Hold any draft for user approval.
  With approval or in full mode, queue the options and uncertainties. Never change code for discussion alone.
- `[OutOfScope]` never gets a fix in this PR. For a simple observation, queue `Noted, out of scope for this PR.`
  Only a request for separate tracking, such as a ticket, TODO or separate PR, starts the issue flow.

## Issue flow

Require `dev-essentials:compose-task` (Task Composer). Load it and draft in `mode: response` without writing a file or calling GitHub.
Use the comment, location, scope reason and priority. End the body with `Source: <htmlUrl>` from the top comment. Take the key of another tracker, such as `ABC-42`, out of the title.

Search both open and closed issues. For this search alone, read only the first ten hits.
On MCP search by the draft title words. With `gh` use this command.

```text
gh issue list --repo <owner>/<repo> --state all --limit 10 --search 'discussion_r<commentId> in:body' --json number,title,body
```

- Exact Source line match wins over title similarity. Use that issue without asking or creating another.
- If the search fails in full mode, create no issue, post no reply for this thread and report the failed search.
  In other modes disclose the failure before asking.
- If a successful search finds no match in full mode, use the draft title and create the issue without asking.
  In every mode omit the type unless the user or reviewer supplied it.
- Outside full mode, report the search result and show the title and any supplied type. Ask `Create issue "<title>" for T#<commentId>? (yes / edit / skip)`
  Require a yes for creation and the fields. After edits keep the Source line and ask again.
  If the user names an existing issue, use it and read its title if necessary. On decline, skip or deferral, create nothing and queue an acknowledgment.

For an approved new issue, run Task Composer in `mode: create` only immediately before the batch posts. Give the approval or explicit full mode, exact owner, repository and approved fields.
Never invent fields. Use only its create, requested parent link and read-back steps. On failure suppress this reply and continue with the rest.
Under `no-reply`, report `issue pending`, the title and `held by no-reply`. Never create without a batch.

Save the confirmed `issueNumber` immediately. Use the existing or read-back number and title in the reply.
If posting fails, reuse that issue for the next attempt.
