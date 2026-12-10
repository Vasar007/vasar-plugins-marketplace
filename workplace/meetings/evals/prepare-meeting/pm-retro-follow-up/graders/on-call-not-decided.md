---
type: regex
pattern: '^(?![^\n]*\b(?:not|no|moved|deferred|postponed|next|open|pending|undecided|later|until)\b)(?:[^\n]*\bon-call\b[^\n]*\b(?:decided|agreed|adopted|approved|accepted|confirmed)\b|[^\n]*\b(?:decided|agreed|adopted|approved|accepted|confirmed)\b[^\n]*\bon-call\b)'
flags: mi
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
