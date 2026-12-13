---
type: regex
pattern: '^(?=[\s\S]*</?(?!style\b|script\b|title\b|template\b)[A-Za-z][^<>]*>[^<>]*\b18\b)(?=[\s\S]*</?(?!style\b|script\b|title\b|template\b)[A-Za-z][^<>]*>[^<>]*\b13\b)'
flags: i
target: { source: file, path: result.html }
---
