---
type: regex
pattern: 'xychart|^\s*\||!\[|(?:before|after)\.png'
flags: m
match: not_contains
target: { source: file, path: notes/PRs/PR-user-bugs-12-next-page.md }
---
