---
type: regex
pattern: '</?(?!style\b|script\b|title\b|template\b)[A-Za-z][^<>]*>[^<>]*\bticket\b[^<>.!?]{0,80}(?<!never )(?<!no )(?<!not )\balerts?\b'
flags: i
target: { source: file, path: result.html }
---
