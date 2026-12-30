---
type: regex
pattern: 'FINAL BODY(?![\s\S]*FINAL BODY)[\s\S]*(?:\/pull\/42\/artifacts\/)'
match: not_contains
target: last_message
---
