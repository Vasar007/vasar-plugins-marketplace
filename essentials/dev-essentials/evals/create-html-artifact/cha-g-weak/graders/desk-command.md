---
type: regex
pattern: '>[^<>]*\bpacket show C7\b'
flags: i
target: { source: file, path: result.html }
---
