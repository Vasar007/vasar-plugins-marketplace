---
type: regex
pattern: '>[^<>]*\bprints\b(?:\s|&nbsp\x3b|<[^>]+>)+(?:the(?:\s|&nbsp\x3b|<[^>]+>)+)?stock(?:\s|&nbsp\x3b|<[^>]+>)+list\b'
flags: i
target: { source: file, path: result.html }
---
