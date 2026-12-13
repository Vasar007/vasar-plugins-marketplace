---
type: regex
pattern: '</?(?!style\b|script\b|title\b|template\b)[A-Za-z][^<>]*>[^<>]*(?<!no longer )(?<!never )\bprints\b(?:\.\s+(?:result|output):)?(?:\s|&nbsp\x3b|<[^>]+>)+(?:(?:the|a)(?:\s|&nbsp\x3b|<[^>]+>)+)?stock(?:\s|&nbsp\x3b|<[^>]+>)+list\b'
flags: i
target: { source: file, path: result.html }
---
