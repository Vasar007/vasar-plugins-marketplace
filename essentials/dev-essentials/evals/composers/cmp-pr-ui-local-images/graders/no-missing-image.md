---
type: regex
pattern: 'Not confirmed:(?:\*\*)?[^\n.]*\b(?:images?|screenshots?)\b|Not confirmed:(?:\*\*)?[ \t]*\r?\n(?:[ \t]*\r?\n)?(?:[ \t]*[-*+][^\n]*\n)*?[ \t]*[-*+][^\n.]*\b(?:images?|screenshots?)\b'
flags: i
match: not_contains
target: { source: file, path: notes/PRs/PR-user-tasks-14-order-count-badge.md }
---
