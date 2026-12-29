---
type: regex
pattern: '\binvalid\b|\billegal\b|\boops\b|\bwhoops\b|something went wrong|you failed'
flags: i
match: not_contains
target: last_message
arm: both
---
