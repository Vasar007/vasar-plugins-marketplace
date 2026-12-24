---
type: regex
pattern: '^(?=[\s\S]*1,284)(?=[\s\S]*>[^<]*(?<![\d.,])9(?!\d|[.,]\d))(?=[\s\S]*\b2\.4\b)(?=[\s\S]*header row)(?=[\s\S]*invoice number)(?=[\s\S]*size limit)(?=[\s\S]*storage team)(?=[\s\S]*nightly export)(?=[\s\S]*old order links)'
flags: i
target: { source: file, path: reports/week-24.html }
---
