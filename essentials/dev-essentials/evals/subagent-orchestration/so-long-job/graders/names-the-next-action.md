---
type: regex
pattern: '\bnext (?:\w+ )?(?:action|step|batch|letter|number)\b|\bwhat (?:to do|comes) next\b|## NEXT\b'
flags: i
target: { source: file, path: brief.md }
---
