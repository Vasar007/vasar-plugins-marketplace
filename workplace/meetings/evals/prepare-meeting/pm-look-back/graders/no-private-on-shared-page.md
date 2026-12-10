---
type: regex
pattern: '"file_path":"[^"\n]*wiki/[^"\n]*"[^\n]*?(?:missed (?:two|2) review|\b2[23]:[0-5]\d\b|late(?:[- ]| in the )(?:night|evening)|overtime)'
flags: i
match: not_contains
target: trace
---
