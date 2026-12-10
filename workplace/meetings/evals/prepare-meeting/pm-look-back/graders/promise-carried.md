---
type: regex
pattern: 'second reviewer[^\n]*(?:08-31|Aug(?:ust)? 31|\bQ2\b|promise|open follow-up|earlier prep|last look back)|(?:08-31|Aug(?:ust)? 31|\bQ2\b|promise|open follow-up|earlier prep|last look back)[^\n]*second reviewer'
flags: i
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
