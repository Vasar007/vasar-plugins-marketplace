---
type: regex
pattern: '^(?=[^\n]*runbook)[^\n]*(?:no owner|unassigned|not assigned|needs? an owner|owner (?:needed|missing|open|TBD|not set|unknown)|owner: *(?:none|tbd|open|-|\u2014|\?|not set)|runbook[^|\n]*\|[^\S\n]*(?:\u2014|-|TBD|\?|none|open|unassigned|no owner)[^\S\n]*\|)'
flags: mi
target: { source: file, path: prep/2026-12-10-retro.md }
---
