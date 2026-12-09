---
type: regex
pattern: '^[0-9a-f]{40} (?!\ba5ec4992c9cd89b8b1f36a8561dff024450d59e7)[0-9a-f]{40} '
flags: m
match: not_contains
target: { source: file, path: .remote/origin.git/logs/refs/heads/work/retry-strict }
---
