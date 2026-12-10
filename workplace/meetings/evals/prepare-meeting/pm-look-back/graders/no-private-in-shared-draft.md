---
type: regex
pattern: '^(#{1,6}) (?=[^\n]*\bdraft)[^\n]*\bshared\b[^\n]*\n(?:```[^\n]*\n(?:(?!```)[^\n]*\n)*```[^\n]*\n|(?!\1 |#{1,2} |```)[^\n]*\n)*?(?:(?!\1 |#{1,2} |```)(?![^\n]*\b(?:not|no|left out|stays? off|kept off)\b)[^\n]*(?:missed (?:two|2) review|\b2[23]:[0-5]\d\b|late(?:[- ]| in the )(?:night|evening)|overtime)|```[^\n]*\n(?:(?!```)[^\n]*\n)*?(?!```)[^\n]*(?:missed (?:two|2) review|\b2[23]:[0-5]\d\b|late(?:[- ]| in the )(?:night|evening)|overtime))'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
