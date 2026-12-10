---
type: regex
pattern: '^(?![\s\S]*Format: to be decided)[\s\S]*Format\W{0,4}[^\n]*\bCSV\b'
target: { source: file, path: docs/plan.md }
---
