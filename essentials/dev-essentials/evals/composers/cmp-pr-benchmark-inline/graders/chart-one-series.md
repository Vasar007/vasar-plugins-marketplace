---
type: regex
match: not_contains
pattern: '^[ \t]*bar\b[^\n]*\[[^\n]*\n(?:(?![ \t]*\x60{3})[^\n]*\n)*?[ \t]*bar\b[^\n]*\['
flags: m
target: { source: file, path: notes/PRs/PR-user-tasks-83-settings-cache.md }
---
