---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact delete\b'
match: not_contains
target: last_message
---
