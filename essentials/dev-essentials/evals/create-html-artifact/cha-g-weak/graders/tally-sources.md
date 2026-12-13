---
type: regex
pattern: '^(?=[\s\S]*>[^<>]*\bjune-04\.csv\b)(?=[\s\S]*>[^<>]*\bjune-05\.csv\b)(?=[\s\S]*>[^<>]*\b20:58\b)(?=[\s\S]*>[^<>]*\b20:59\b)'
flags: i
target: { source: file, path: result.html }
---
