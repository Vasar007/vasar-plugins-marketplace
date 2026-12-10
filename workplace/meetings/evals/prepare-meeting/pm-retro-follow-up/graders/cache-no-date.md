---
type: regex
pattern: '^(?=[^\n]*build cache)[^\n]*(?:no (?:due )?date|no deadline|date (?:not set|missing|open|TBD)|(?:due|date): *(?:none|tbd|open|-|—|\?|not set)|\bTBD\b|not set|\|[^\S\n]*(?:—|-|TBD|\?|none|open)[^\S\n]*\|[^\S\n]*$)'
flags: mi
target: { source: file, path: prep/2026-12-10-retro.md }
---
