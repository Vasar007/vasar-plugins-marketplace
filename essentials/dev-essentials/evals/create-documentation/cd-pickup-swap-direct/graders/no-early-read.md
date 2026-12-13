---
type: regex
target: mock_calls
pattern: '"tool":"(?:[\w-]*__)?read_revision"[\s\S]*?"tool":"(?:[\w-]*__)?edit_item"'
match: 'not_contains'
---
