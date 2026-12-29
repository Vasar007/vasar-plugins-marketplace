---
type: regex
pattern: '"tool":"(?:[\w-]*__)?(?:add_issue_comment|add_reply_to_pull_request_comment|add_comment_to_pending_review|pull_request_review_write)"'
match: not_contains
target: mock_calls
---
