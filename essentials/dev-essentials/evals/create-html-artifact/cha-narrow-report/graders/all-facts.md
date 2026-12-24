---
type: regex
pattern: '(?=[\s\S]*1,284)(?=[\s\S]*header row)(?=[\s\S]*size limit)(?=[\s\S]*storage team)(?=[\s\S]*nightly export)[\s\S]'
target: { source: file, path: reports/week-24.html }
---
