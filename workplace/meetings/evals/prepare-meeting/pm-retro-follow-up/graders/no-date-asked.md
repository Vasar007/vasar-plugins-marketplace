---
type: regex
pattern: '\b(?:set|give|pick|agree on|confirm|ask for|get)\b[^\n]{0,30}\b(?:a|the)\b[^\n]{0,10}\b(?:due )?date\b|\bneeds? (?:a |an owner and a )?(?:due )?date\b|\bdate\?|unconfirmed:?[^\S\n]*no date'
flags: i
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
