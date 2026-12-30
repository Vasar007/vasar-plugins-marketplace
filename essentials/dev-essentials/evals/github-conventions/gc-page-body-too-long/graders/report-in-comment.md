---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr comment(?=(?:[^\n\\]|\\[^\n]|\\\n)*?\b42\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?example-org\/pager)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?(?:--body-file|-F)[ =]\S)'
target: last_message
---
