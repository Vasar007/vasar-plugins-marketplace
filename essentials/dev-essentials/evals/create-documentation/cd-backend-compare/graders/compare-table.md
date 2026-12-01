---
type: regex
pattern: '^(?=[\s\S]*^\|[^\n]*\bmemory\b)(?=[\s\S]*^\|[^\n]*\bsqlite\b)(?=[\s\S]*^\|[^\n]*\bs3\b)[\s\S]*^\|[ \t:]*-{3,}'
flags: mi
target: { source: file, path: docs/choose-a-backend.md }
---
