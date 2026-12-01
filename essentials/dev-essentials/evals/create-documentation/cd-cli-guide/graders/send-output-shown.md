---
type: regex
pattern: '(?:```|~~~)[^\n]*\n(?:(?!```|~~~)[\s\S])*?relay send\b(?:(?!```|~~~)[\s\S])*?Queued \S+ jobs on backend'
flags: i
target: { source: file, path: docs/cli.md }
---
