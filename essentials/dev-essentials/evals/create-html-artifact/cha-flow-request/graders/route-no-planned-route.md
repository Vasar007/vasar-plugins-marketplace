---
type: regex
pattern: '(?:⇥|→|-->|─►|->)[ \t]*\[?(?:on-hold|refunded)\b(?![^\n]*(?:TODO|comment))'
match: not_contains
target: last_message
---
