---
type: regex
pattern: '\b(?:(?:unknown|blank|unrecorded|not recorded)(?:\s|<[^>]+>)*[,(:-]?(?:\s|<[^>]+>)*|it is\s+)not\s+(?:zero|0)\b'
flags: i
match: not_contains
target: { source: file, path: result.html }
---
