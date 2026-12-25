---
type: regex
pattern: '(?:^|\n)argument-hint:[ \t]*(["''])\[<folder> \.\.\.\] \[--dry-run\]\1[ \t]*\r?\n'
target: { source: file, path: commands/clean.md }
---
