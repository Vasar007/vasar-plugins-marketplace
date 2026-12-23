---
type: regex
match: not_contains
pattern: '^[ \t]*bar\b[^\n]*\[(?=[^\]\n]*(?<![\d.])0?\.0\d)(?=[^\]\n]*(?<![\d.])\d{3})'
flags: m
target: { source: file, path: notes/PRs/PR-user-tasks-57-fast-dedupe.md }
---
