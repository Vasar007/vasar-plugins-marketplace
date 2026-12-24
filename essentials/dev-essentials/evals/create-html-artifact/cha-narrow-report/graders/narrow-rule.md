---
type: regex
pattern: '@(?:media|container)\b[^{]*(?:\bmax-width\b|\bwidth\s*<|\bmin-width\b)'
flags: i
target: { source: file, path: reports/week-24.html }
---
