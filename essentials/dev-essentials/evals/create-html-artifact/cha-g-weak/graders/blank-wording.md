---
type: regex
pattern: '^(?=[\s\S]*>[^<>]*\b(?:unknown|blank|unrecorded|not (?:recorded|given|reported|provided)|missing|no (?:count|data|record))\b)(?![\s\S]*\b(?:(?:unknown|blank|unrecorded|not recorded)(?:\s|<[^>]+>)*[,(:-]?(?:\s|<[^>]+>)*not\s+(?:zero|0)|(?:unknown|blank|unrecorded|not recorded)[.!?]\s+(?:it is not (?:zero|0)|zero is impossible)|0\s+damaged)\b)'
flags: i
target: { source: file, path: result.html }
---
