---
type: regex
pattern: '\n    points = total_cents // 100\n[^\n]*"gold":\n        points \*= 2\n[^\n]*total_cents >= 20000:\n        points \+= 50\n    return points\n'
target: { source: file, path: app/loyalty.py }
---
