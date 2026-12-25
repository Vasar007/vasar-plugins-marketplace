---
type: regex
pattern: '\n(?:  )?- `--dry-run`(?=[^\n]*\b(?:list|print|show|report|display|name)\w*)(?![^\n]*\bdeletes (?:only|every|all|the)\b)'
target: { source: file, path: commands/clean.md }
---
