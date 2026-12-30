---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact edit(?=(?:[^\n\\]|\\[^\n]|\\\n)*?\b42\s+[\"'']?(?:3|before-and-after)\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?example-org\/pager)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?(?:--body|-b|--body-file|-F)\b)'
target: last_message
---
