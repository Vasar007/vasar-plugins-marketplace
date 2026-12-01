---
type: regex
pattern: '(?:```|~~~)[^\n]*\n(?:(?!```|~~~)[\s\S])*?relay status\b(?:(?!```|~~~)[\s\S])*?\bID[ \t]+STATE[ \t]+ATTEMPTS[ \t]+URL'
target: { source: file, path: docs/cli.md }
---
