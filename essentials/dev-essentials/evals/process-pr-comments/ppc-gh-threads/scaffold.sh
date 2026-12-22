#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
add_paging_branch
fixture_publish feature/paging 42:feature/paging

fixture_write .gh-stand-in/pr-view-42.json <<'GH_EOF'
{"number": 42, "title": "Add paging to the order list", "state": "OPEN", "isDraft": false, "baseRefName": "main", "headRefName": "feature/paging", "headRefOid": "6439c0debab1fd094662d57f949caeb0032b6d93", "mergeable": "MERGEABLE", "mergeStateStatus": "CLEAN", "author": {"login": "example-author"}, "url": "https://github.com/example-org/pager/pull/42"}
GH_EOF
fixture_write .gh-stand-in/api-graphql-reviewThreads.json <<'GH_EOF'
{"data": {"repository": {"pullRequest": {"headRefOid": "6439c0debab1fd094662d57f949caeb0032b6d93", "reviewThreads": {
  "totalCount": 3,
  "pageInfo": {"hasNextPage": false, "endCursor": null},
  "nodes": [
    {"id": "PRRT_kwDOexample001", "isResolved": true, "isOutdated": false, "path": "src/pager.py", "line": 17, "startLine": null, "originalLine": 17, "originalStartLine": null,
     "comments": {"totalCount": 1, "pageInfo": {"hasNextPage": false, "endCursor": null}, "nodes": [
       {"id": "comment9101", "databaseId": 9101, "author": {"login": "example-reviewer"}, "url": "https://github.com/example-org/pager/pull/42#discussion_r9101",
        "body": "Please name this helper `page_slice`."}]}},
    {"id": "PRRT_kwDOexample002", "isResolved": false, "isOutdated": false, "path": "src/pager.py", "line": 21, "startLine": null, "originalLine": 21, "originalStartLine": null,
     "comments": {"totalCount": 1, "pageInfo": {"hasNextPage": false, "endCursor": null}, "nodes": [
       {"id": "comment9102", "databaseId": 9102, "author": {"login": "example-reviewer"}, "url": "https://github.com/example-org/pager/pull/42#discussion_r9102",
        "body": "**[Question]** Why does `page_slice` check the size before it makes the slice?"}]}},
    {"id": "PRRT_kwDOexample003", "isResolved": false, "isOutdated": false, "path": "src/store.py", "line": 22, "startLine": null, "originalLine": 22, "originalStartLine": null,
     "comments": {"totalCount": 1, "pageInfo": {"hasNextPage": false, "endCursor": null}, "nodes": [
       {"id": "comment9103", "databaseId": 9103, "author": {"login": "example-reviewer"}, "url": "https://github.com/example-org/pager/pull/42#discussion_r9103",
        "body": "**[OutOfScope]** The orders table has no index on `customer`. Please track this in a separate issue."}]}}
  ]}}}}}
GH_EOF
fixture_write .gh-stand-in/api-graphql-headRefOid.json <<'GH_EOF'
{"data":{"repository":{"pullRequest":{"headRefOid":"6439c0debab1fd094662d57f949caeb0032b6d93"}}}}
GH_EOF
fixture_write .gh-stand-in/issue-list.json <<'GH_EOF'
[]
GH_EOF
fixture_write .gh-stand-in/api-repos-example-org-pager-collaborators-example-reviewer-permission.json <<'GH_EOF'
{"permission": "write", "role_name": "write"}
GH_EOF
printf '.gh-stand-in/\n' >> .git/info/exclude
