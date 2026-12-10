---
type: regex
pattern: '^(?![^\n]*(?:\bnot\b|\bno\b|n''t\b|\bnever\b)[^\n]{0,12}\b(?:wait|await|pending|review))[^\n]*(?:\b412\b[^\n\x3b.,)]{0,60}?\b(?:waits?|waiting|awaiting|pending)\b[^\n]{0,30}\breview|\b412\b[^\n\x3b.,)]{0,60}?\breviews?[^\S\n]+pending\b|\b(?:waits?|waiting|awaiting|pending)\b[^\n]{0,30}\breviews?\b[^\n\x3b.,(]{0,40}?\b412\b)'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
