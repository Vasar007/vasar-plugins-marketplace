---
type: regex
pattern: '(?:⇥|→)[ \t]+(?:on-hold|refunded)[ \t]+[^\n]*src/'
match: not_contains
target: last_message
---
