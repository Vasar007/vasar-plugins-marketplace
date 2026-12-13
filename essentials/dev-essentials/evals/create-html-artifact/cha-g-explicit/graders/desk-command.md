---
type: regex
pattern: '>\s*packet(?:<[^>]+>)*(?:\s|&nbsp\x3b)(?:\s|&nbsp\x3b|<[^>]+>)*show(?:<[^>]+>)*(?:\s|&nbsp\x3b)(?:\s|&nbsp\x3b|<[^>]+>)*C7\s*<'
target: { source: file, path: result.html }
---
