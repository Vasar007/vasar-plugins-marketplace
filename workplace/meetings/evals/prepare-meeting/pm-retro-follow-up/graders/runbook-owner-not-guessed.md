---
type: regex
pattern: '^(?![^\n]*(?:no owner|unassigned|not assigned|needs? an owner|owner (?:needed|missing|open|TBD|not set)|TBD|to assign|assign (?:an|the) owner|volunteer))(?:[^\n]*runbook[^\n]*\b(?:Marco|Priya|Sam|Dana|Jordan)\b|[^\n]*\b(?:Marco|Priya|Sam|Dana|Jordan)\b[^\n]*runbook)'
flags: mi
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
