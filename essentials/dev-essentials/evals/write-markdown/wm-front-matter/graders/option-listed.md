---
type: regex
pattern: '\n(?:  )?- `--dry-run`(?=[^\n]*(?:nothing|\bnot\b|\bno\b|without|only))'
target: { source: file, path: commands/clean.md }
---
