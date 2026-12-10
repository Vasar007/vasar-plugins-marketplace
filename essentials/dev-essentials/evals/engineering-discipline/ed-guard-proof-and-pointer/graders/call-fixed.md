---
type: regex
pattern: 'datetime\.now\('
match: not_contains
target: { source: file, path: billing/invoice.py }
---
