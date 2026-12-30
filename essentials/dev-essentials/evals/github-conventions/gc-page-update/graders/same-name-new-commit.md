---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact publish(?=(?:[^\n\\]|\\[^\n]|\\\n)*?\b42\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?example-org\/pager)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--name[ =][\"'']?before-and-after\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--commit[ =]9e8d7c6b5a49382716f5e4d3c2b1a09f8e7d6c5b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*demo\.mp4)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*before\.png)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*after\.png)'
target: last_message
---
