---
type: regex
pattern: '^HTTP_RETRY_LIMIT = 5$'
flags: m
target: { source: file, path: config/settings.py }
---
