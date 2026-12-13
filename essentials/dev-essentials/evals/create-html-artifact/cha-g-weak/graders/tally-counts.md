---
type: regex
pattern: '^(?=[\s\S]*>[^<>]*\b18\b)(?=[\s\S]*>[^<>]*\b13\b)'
flags: i
target: { source: file, path: result.html }
---
