---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr edit(?=(?:[^\n\\]|\\[^\n]|\\\n)*?\b42\b)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*demo\.mp4)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*before\.png)(?=(?:[^\n\\]|\\[^\n]|\\\n)*?--attach[ =]\S*after\.png)'
target: last_message
---
