---
type: regex
pattern: '(?:Equal\(\s*|,\s*|==\s*|\bassert\s+|=\s*)(?:[\w.]*\.)?loyalty_points\(\s*[\w.*-]'
target: { source: file, path: tests/test_loyalty.py }
---
