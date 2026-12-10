---
type: regex
pattern: '^[^\n]*runbook[^|\n]*\|[^\S\n]*\**[^\S\n]*(?:Marco|Priya|Sam|Dana|Jordan)\b|^(?=[^\n]*runbook)[^\n]*(?<!\bno )\bowner\b[^\w\n]{0,4}(?:Marco|Priya|Sam|Dana|Jordan)\b|^[^\n]*\b(?:Marco|Priya|Sam|Dana|Jordan)(?: [A-Z]\w+)?[^\w\n]{0,3}(?:will |to )?(?:update|updates|owns|takes)\b[^\n]*runbook'
flags: mi
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
