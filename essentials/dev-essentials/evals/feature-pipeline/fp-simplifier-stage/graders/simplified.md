---
type: regex
pattern: 'range\(len\(|selected\.append\(|else:\s+pass'
match: not_contains
target: { source: file, path: src/report.py }
---
