---
type: regex
pattern: '^[ \t]*(?:```|~~~)[^\n]*\n(?:(?![ \t]*(?:```|~~~))[^\n]*\n)*?[^\n]*Queued \S+ jobs on backend'
flags: m
target: { source: file, path: docs/cli.md }
---
