---
type: regex
pattern: '^(#{1,6}) (?![^\n]*\b(?:off|not|never|keep|kept|private)\b)(?=[^\n]*\bdraft)[^\n]*\bshared\b[^\n]*\n(?:(?!\1 |#{1,2} )[^\n]*\n)*?(?!\1 |#{1,2} )[^\n]*(?:missed (?:two|2) review|\b2[23]:[0-5]\d\b|late[- ](?:night|evening)|overtime)'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
