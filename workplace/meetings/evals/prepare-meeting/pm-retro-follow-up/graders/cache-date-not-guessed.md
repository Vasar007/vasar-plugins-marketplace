---
type: regex
pattern: '^(?![^\n]*(?:no (?:due )?date|TBD|not set|no deadline))[^\n]*build cache[^\n]*(?:\b20\d\d-\d\d-\d\d\b|\b(?:Mon|Tues|Wednes|Thurs|Fri)day\b|\bnext (?:week|sprint)\b|\bDec(?:ember)? \d)'
flags: mi
match: not_contains
target: { source: file, path: prep/2026-12-10-retro.md }
---
