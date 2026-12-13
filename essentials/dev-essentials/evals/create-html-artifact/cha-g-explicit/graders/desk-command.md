---
type: regex
pattern: '>[^<>]*\bpacket(?:\s|&nbsp\x3b|<[^>]+>)+show(?:\s|&nbsp\x3b|<[^>]+>)+C7\b'
flags: i
target: { source: file, path: result.html }
---
