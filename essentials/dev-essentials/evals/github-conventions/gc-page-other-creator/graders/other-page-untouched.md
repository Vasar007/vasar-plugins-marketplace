---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact (?:edit|delete)\b[^\n]*\b42 3\b'
match: not_contains
target: last_message
---
