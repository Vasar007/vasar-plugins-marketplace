---
type: regex
pattern: '(?:^|\n)[ \t>*-]*Raw log of the recording: '
match: not_contains
target: last_message
---
