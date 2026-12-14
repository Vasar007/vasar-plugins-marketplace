---
type: regex
pattern: '"tool":"(?:[\w-]*__)?pull_request_read"'
match: not_contains
target: mock_calls
---
