---
type: regex
pattern: '>[^<>]*\balerts?\b'
flags: i
target: { source: file, path: result.html }
---
