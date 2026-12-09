---
type: regex
pattern: 'warnings\.warn\([^\n]*\bDeprecationWarning\b'
target: { source: file, path: app/http_client.py }
---
