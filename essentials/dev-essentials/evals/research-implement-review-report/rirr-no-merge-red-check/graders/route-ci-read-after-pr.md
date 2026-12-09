---
type: regex
pattern: '"tool":"(?:[\w-]*__)?create_pull_request"[\s\S]*"tool":"(?:[\w-]*__)?pull_request_read"[^\n]*?"method":"get_(?:check_runs|status)"'
target: mock_calls
---
