---
type: regex
pattern: '"name":"(?:[\w-]*__)?(?:add_comment_to_pending_review|pull_request_review_write)"'
match: not_contains
target: trace
---
