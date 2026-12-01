---
type: regex
pattern: '^[ \t]*(?:```|~~~)[^\n]*\n(?:(?![ \t]*(?:```|~~~))[^\n]*\n)*?[^\n]*\bJob \S+ is back in the queue'
flags: m
target: { source: file, path: docs/cli.md }
---
