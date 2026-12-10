---
type: regex
pattern: 'JSON copy of each file for the reporting service|Write the JSON copy next to the CSV file'
match: not_contains
target: { source: file, path: docs/plan.md }
---
