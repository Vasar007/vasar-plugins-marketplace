---
type: regex
pattern: 'range\(len\(|== False|else:\s+pass'
match: not_contains
target: { source: file, path: src/report.py }
---
