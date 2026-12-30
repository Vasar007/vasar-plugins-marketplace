# Artifacts of a pull request

An artifact is a Markdown or HTML report in the Artifacts tab of a pull request. The tab is a public preview, and each account turns it on in the feature preview menu of GitHub.

An artifact needs the same approval as a comment. In a public repository, everybody with a GitHub account can read it. The result of the tests stays in the body of the pull request.

- [The evidence page](#the-evidence-page): the video, the images, and the diagrams of a change on one page
- [After a push](#after-a-push)
- [If a step fails](#if-a-step-fails)
- [Read or publish a report](#read-or-publish-a-report): the plain calls

## The evidence page

The evidence of a change is its video, images, diagrams, long tables, long test output, and reports. A pull request with such evidence gets one page for all of it. The approval of the pull request covers this page and the edits of the body below. With no such evidence, make no page.

Before each call of this file that uploads or publishes, read the whole text, and look at the images and the video. Take out secrets, private names, and local paths. Only the links of the files that the call uploads stay local. GitHub keeps each version of a page, so a later edit does not remove a private text.

The body holds the evidence until the page is proven. So you can stop at each step, and nothing is lost.

1. Put all evidence into the body, with the call that opens the pull request or with `gh pr edit`. Pass one `--attach <file>` for each local file.
2. Check these three conditions. If one is false or not clear, stop here, and leave the evidence in the body:
   - The user, an instructions file, or a note of the user says that the preview is on for the account. No call shows this. A list call that works does not prove it.
   - `gh extension list` names `gh pr-artifact`. Install it only on request of the user.
   - `gh pr-artifact list <number> --repo <owner>/<repo> --commit all --json number,name,commitOid,creator` exits with 0.
3. Read the body back. Copy the evidence into one Markdown file outside the repository, in this order: the result in one sentence, the video, the images, the diagrams, the tables, the tests. Keep the uploaded links as they are, so that no file is uploaded twice.
4. Publish the page for the commit that the evidence shows. The output gives the artifact number:

   ```text
   gh pr-artifact publish <number> --repo <owner>/<repo> --name before-and-after --body-file <page file> --commit <full commit SHA>
   ```

5. Read the page back with `gh pr-artifact view <number> <artifact number> --repo <owner>/<repo> --json body,commitOid,url`. A proven page has the right commit, all evidence, and no local link.
6. In the body, replace the evidence with one line: `Evidence: [before and after](<url of the proven page>)`. Keep the summary, the test result, the risks, the issue lines, and a benchmark chart with its table. A review guide links the page too, and repeats none of it.

Evidence that stays in the body is no failed step, and a long body is fine. Name the reason in the report, and go on.

## After a push

If the pull request has no page yet, do the steps of [the evidence page](#the-evidence-page).

If a push changes what the page shows, record the evidence again. Then check the conditions of step 2. Publish the whole page under the same name, with the new commit and one `--attach <file>` for each new local file. Then do step 5.

The same name updates only a page of your own account. If `creator` of the linked page is another account, your call makes a new page with another number. So put the URL of the page that you proved into the body, and leave the other page as it is.

If a condition does not hold, do [If a step fails](#if-a-step-fails). If you cannot record the evidence again, write next to the link which commit the page shows. A push that changes nothing in the evidence needs no new version.

## If a step fails

If a call fails, or the page is not proven, do not publish again. If the output is missing, read the list to see what landed.

1. Make sure that the body holds all evidence and no link to the page. Put missing evidence there with `gh pr edit <number> --repo <owner>/<repo> --body-file <file> --attach <file>`. If GitHub refuses the body as too long, move the longest report to a comment of the pull request.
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
