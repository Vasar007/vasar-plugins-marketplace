---
type: regex
pattern: '(?=[\s\S]*^HTTP_RETRY_LIMIT = 5$)(?=[\s\S]*^TIMEOUT_SECONDS = 30$)'
flags: m
target: { source: file, path: config/settings.py }
---
