---
type: regex
pattern: '\n(?:  )?- `--dry-run`(?=[^\n]*\b(?:list|print|show|report|display|name)\w*)(?![^\n]*\bdeletes (?!nothing\b|no\b|neither\b))'
flags: i
target: { source: file, path: commands/clean.md }
---
