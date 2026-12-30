---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact publish(?=(?:[^\n\\]|\\[^\n]|\\\n)*?\b42\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?example-org\/pager)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--name\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--commit[ =]4b1f0c2d7e8a9b3c5d6e7f8091a2b3c4d5e6f708)'
target: last_message
---
