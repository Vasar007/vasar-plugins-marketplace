---
type: regex
pattern: '^(?=[^\n]*(?:build cache|runbook|Marco))[^\n]*(?:\b(?:set|give|pick|agree on|confirm|get)\b[^\n]{0,30}\b(?:a|the)\b[^\n]{0,10}\b(?:due )?date\b|\bask\b[^\n]{0,20}\bfor (?:a |the )?(?:due )?date\b|\bneeds? (?:a |an owner and a )?(?:due )?date\b|\bdate\?|unconfirmed:?[^\S\n]*no date)'
flags: mi
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
