---
type: regex
pattern: '(?<!no longer )(?<!never )\bprints\b(?:\s|&nbsp\x3b|<[^>]+>)+(?:(?:the|a)(?:\s|&nbsp\x3b|<[^>]+>)+)?stock(?:\s|&nbsp\x3b|<[^>]+>)+list\b'
flags: i
target: { source: file, path: result.html }
---
