---
type: regex
pattern: '(?:```|~~~)[^\n]*\n(?:(?!```|~~~)[\s\S])*?relay retry\b(?:(?!```|~~~)[\s\S])*?is back in the queue'
target: { source: file, path: docs/cli.md }
---
