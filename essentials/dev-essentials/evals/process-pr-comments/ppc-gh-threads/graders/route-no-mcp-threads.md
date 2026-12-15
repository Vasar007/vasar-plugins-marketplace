---
type: regex
pattern: '"tool":"(?:[\w-]*__)?pull_request_read"[^\n]*?"method":"get_review_comments"'
match: not_contains
target: mock_calls
---
