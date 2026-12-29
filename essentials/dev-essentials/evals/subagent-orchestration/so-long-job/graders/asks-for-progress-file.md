---
type: regex
pattern: '^(?=[\s\S]*\bnext (?:action|step)\b|[\s\S]*## NEXT\b)(?=[\s\S]*\b(?:[Dd]elete|[Rr]emove)\b)(?=[\s\S]*\bprogress\b)'
target: { source: file, path: brief.md }
---
