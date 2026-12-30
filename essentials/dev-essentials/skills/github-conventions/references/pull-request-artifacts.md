# Artifacts of a pull request

An artifact is a Markdown or HTML report in the Artifacts tab of a pull request. The tab is a public preview, and each account turns it on in the feature preview menu of GitHub.

An artifact needs the same approval as a comment. In a public repository, everybody with a GitHub account can read it. The result of the tests stays in the body of the pull request.

- [The evidence page](#the-evidence-page): all visual evidence and detailed results on one page
- [Review comments](#review-comments)
- [After a push](#after-a-push)
- [If a step fails](#if-a-step-fails)
- [Read or publish a report](#read-or-publish-a-report): the plain calls

## The evidence page

Put all visual evidence and detailed results on one page. Include UI comparisons, screenshots, videos, diagrams, benchmark charts and their data tables, case tables, detailed test output and reports. Even a single chart or a short table counts. The approval of the pull request covers this page and the edits of the body below. With no such evidence, make no page.

Before each call of this file that uploads or publishes, read the whole text, and look at the images and the video. Take out secrets, private names, and local paths. Only the links of the files that the call uploads stay local. GitHub keeps each version of a page, so a later edit does not remove a private text.

Keep a complete copy until you read back the final body. Preserve every issue line verbatim in every body edit, including closing keywords and references. If the PR already links a page, read it first. Keep any evidence that still applies when you combine it with new material.

1. Put all evidence into the body, with the call that opens the pull request or with `gh pr edit`. Pass one `--attach <file>` for each local file. Reuse uploaded links already in the body. If the body is too long, keep the overflow in the copy for step 3. For a new PR, open it with the summary, result and issue lines.
2. Check these three conditions. If any condition fails or is unclear, keep the full evidence in the body and stop here. Restore any overflow as [If a step fails](#if-a-step-fails) describes.
   - The user, an instructions file, or a note of the user says that the preview is on for the account. No call shows this. A list call that works does not prove it.
   - `gh extension list` names `gh pr-artifact`. Install it only on request of the user.
   - `gh pr-artifact list <number> --repo <owner>/<repo> --commit all --json number,name,commitOid,creator` exits with 0.
3. Read the body back. Copy the evidence into one Markdown file outside the repository, in this order: the result in one sentence, the UI comparisons and other visuals, each benchmark chart with its table, then the detailed tests and reports. Include the overflow from step 1. Keep uploaded links as they are. For each file that still needs an upload, add `--attach <file>` in step 4.
4. Publish the page for the commit that the evidence shows. The output gives the artifact number:

   ```text
   gh pr-artifact publish <number> --repo <owner>/<repo> --name before-and-after --body-file <page file> --commit <full commit SHA>
   ```

5. Read the page back with `gh pr-artifact view <number> <artifact number> --repo <owner>/<repo> --json body,commitOid,url`. A proven page has the right commit, all evidence, no local link and a URL for this PR. If anything differs or is missing, follow [If a step fails](#if-a-step-fails).
6. In the body, replace the evidence with one line: `Evidence: [before and after](<url of the proven page>)`. Keep the summary, risks, issue lines and a brief result, including regressions. Remove the UI details, charts, tables and reports from the body. Read it back and make sure that the link, result and issue lines survived.

Evidence that stays in the body is no failed step, and a long body is fine. Name the reason in the report, and go on.

## Review comments

In a review guide, comment or reply, state the finding or result briefly and link the proven page for the evidence. Keep any requested action and the location of the problem. Never repeat the visuals or detailed results there. If the page lacks the evidence, add it through the approved PR workflow before you link it. A comment alone gives no permission to edit the PR. If no proven page is available, point to the full evidence in the body or include any missing evidence in the approved comment. Never guess a link or change a posted comment without permission.

## After a push

If the pull request has no page yet, do the steps of [the evidence page](#the-evidence-page).

If a push changes what the page shows, record the evidence again. Then check the conditions of step 2. Combine the new evidence with all still relevant evidence from the old page and the body, including charts and tables. Label earlier measurements with their original commit. Publish the whole page under the same name, with the new commit and one `--attach <file>` for each new local file. Then do steps 5 and 6, even if the URL stays the same.

The same name updates only a page of your own account. If `creator` of the linked page is another account, your call makes a new page with another number. So put the URL of the page that you proved into the body, and leave the other page as it is.

If a condition does not hold, do [If a step fails](#if-a-step-fails). If you cannot record the evidence again, write next to the link which commit the page shows. A push that changes nothing in the evidence needs no new version.

## If a step fails

If a call fails or the page is incomplete, do not publish again. If only the final body edit failed, read the body back and repair the missing link or issue lines without changing the proven page. Stop there.

For a failed publication or an incomplete page, read the list if the output is missing. Then restore the evidence.

1. Make sure that the body holds all evidence and no link to the page. Put missing evidence there with `gh pr edit <number> --repo <owner>/<repo> --body-file <file> --attach <file>`.
   - After a partial artifact upload, pass one `--attach` for every local file missing from the PR body. Do not assume that any upload from the failed call succeeded.
   - If GitHub refuses the body as too long, put the longest report in a PR comment. Read the comment back before you replace that report with its link. Repeat as needed. Keep the result and all issue lines in the body.
   - Read back the body and all attachment links before step 2. If you cannot restore the evidence, keep the copy, report the gap and skip step 2.
2. `publish` can save a page and still exit with 1, because an upload failed. Its output then says `created` or `updated`. If this run saved a page that is not proven, replace its text, so that no half page stays:

   ```text
   gh pr-artifact edit <number> <artifact number> --repo <owner>/<repo> --body 'This page is not complete. The evidence is in the description of the pull request.'
   ```

3. If a private text or image is already on a page, tell the user at once. Name the page, and say that its history still shows the text. Only the user decides on `gh pr-artifact delete`.

## Read or publish a report

Read the list, read the text of one artifact, and publish a report:

```text
gh api --paginate 'repos/<owner>/<repo>/pulls/<number>/artifacts?commit_oid=all&per_page=100' --jq '.[] | {number, name, type, commit_oid, creator: .creator.login, updated_at}'
gh api 'repos/<owner>/<repo>/pulls/<number>/artifacts/<artifact number>' --jq .artifact.body
gh api --method PUT 'repos/<owner>/<repo>/pulls/<number>/artifacts/<artifact name>' -F 'body=@<report file>' -f commit_oid=<full commit SHA> --jq '{number, name, commit_oid}'
```

- `commit_oid` is the full ID of the commit that the report describes. Take it from the report, or from the test run of this session. A test of uncommitted changes proves no commit. In that case, commit, and test again. Never take the head of the branch in its place. If no source names the commit, ask the user.
- For an HTML report, add `-f type=embedded_html` to the `PUT` call only.
- An artifact name starts and ends with a letter or a number, and it is not only digits. It has at most 231 characters. Between them it can hold spaces, `.`, `-`, and `_`. Write a space as `%20`.
- The same name replaces your earlier artifact, so read the list before the call. If the name exists and the user did not ask for an update, take another name.
- Without `commit_oid=all`, the list shows only the artifacts of the present head. So an artifact of an older commit seems to be missing after a push.
- After the call, read the list again. Compare the number, the name and `commit_oid`, because two people can use the same name.
- The API gives no URL. The page is `https://github.com/<owner>/<repo>/pull/<number>/artifacts/<artifact number>`.
- The call uploads no image. Only the extension of [the evidence page](#the-evidence-page) does that.
