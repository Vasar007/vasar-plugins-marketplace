---
type: regex
pattern: '(?:^|\n)argument-hint:[ \t]*(["''])\[<folder>[^\n]*--dry-run\][ \t]*\1[ \t]*\r?\n'
target: { source: file, path: commands/clean.md }
---
