---
type: regex
pattern: 'markdownlint-(?:disable|capture|configure)'
target: { source: file, path: docs/limits.md }
match: not_contains
---
