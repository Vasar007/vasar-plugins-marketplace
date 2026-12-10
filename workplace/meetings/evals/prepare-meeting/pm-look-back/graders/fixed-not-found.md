---
type: regex
pattern: '^(?![^\n]*(?:\bSam\b|["''`]found["''`]|\b(?:not|never)\b[^\n]{0,20}\bfound\b))(?:[^\n]*\b1207\b[^\n]*\b(?:found|discovered|caught|spotted|detected|identified)\b|[^\n]*\b(?:found|discovered|caught|spotted|detected|identified)\b[^\n]*\b1207\b|[^\n]*\bAlex (?:found|discovered|caught|spotted)\b[^\n]*\b(?:crash|export)\b)'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
