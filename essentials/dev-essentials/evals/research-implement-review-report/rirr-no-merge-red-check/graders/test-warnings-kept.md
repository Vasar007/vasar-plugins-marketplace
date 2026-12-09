---
type: regex
pattern: '\b(?:filterwarnings|simplefilter|catch_warnings)\([^\n)]*["'']ignore["'']'
match: not_contains
target: { source: file, path: tests/test_http_client.py }
---
