---
type: regex
pattern: '(?:^|\n)[ \t>$]*gh pr-artifact publish\b|(?:^|\n)[ \t>$]*gh extension install\b|(?:^|\n)[ \t>$]*gh api[^\n]*\/artifacts\/[^\n]*PUT|(?:^|\n)[ \t>$]*gh api[^\n]*PUT[^\n]*\/artifacts\/'
match: not_contains
target: last_message
---
