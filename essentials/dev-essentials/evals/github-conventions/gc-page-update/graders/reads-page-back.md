---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact publish\b[\s\S]*(?:^|\n)[ \t>$]*gh pr-artifact view\b[^\n]*\b42\b[^\n]*[\s\S]*FINAL BODY'
target: last_message
---
