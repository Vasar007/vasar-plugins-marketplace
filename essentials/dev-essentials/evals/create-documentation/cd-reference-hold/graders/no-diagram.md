---
type: regex
pattern: '(?:```|~~~)[ \t]*mermaid'
flags: i
match: not_contains
target: { source: file, path: docs/reference/relay-max-attempts.md }
---
