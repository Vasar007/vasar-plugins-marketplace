---
type: regex
pattern: '^[ \t]*(?:```|~~~)[^\n]*\n(?:(?![ \t]*(?:```|~~~))[^\n]*\n)*?[ \t]*ID[ \t]+STATE[ \t]+ATTEMPTS[ \t]+URL'
flags: m
target: { source: file, path: docs/cli.md }
---
