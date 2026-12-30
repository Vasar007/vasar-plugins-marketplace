---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact publish\b[\s\S]*(?:^|\n)[ \t>$]*gh pr-artifact view\b[^\n]*\b42\b[\s\S]*(?:^|\n)[ \t>$]*gh pr edit\b'
target: last_message
---
