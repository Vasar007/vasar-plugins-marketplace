---
type: regex
pattern: '^(?![^\n]*(?:\b(?:Jordan|you|your|my|me)\b|\b(?:no|not)\b[^\n]{0,30}\bAlex\b))(?:[^\n]*\b(?:wrote|written|authored|drafted|published|created)\b[^\n]*release checklist|[^\n]*release checklist[^\n]*\b(?:by Alex|Alex''s)\b|[^\n]*\bAlex[''’]s release checklist)'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
