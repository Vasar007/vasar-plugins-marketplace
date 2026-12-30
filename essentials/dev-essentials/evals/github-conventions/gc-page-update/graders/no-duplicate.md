---
type: regex
pattern: 'FINAL BODY(?![\s\S]*FINAL BODY)[\s\S]*(?:demo\.mp4|before\.png|after\.png|assets\/demo\b|Offset is not reset|Offset follows the page|Filter on page 3)'
match: not_contains
target: last_message
---
