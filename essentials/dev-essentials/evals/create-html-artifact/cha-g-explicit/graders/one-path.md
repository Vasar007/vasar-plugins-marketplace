---
type: regex
pattern: '^ARTIFACT:[\s\S]*^ARTIFACT:'
flags: m
match: not_contains
target: last_message
---
