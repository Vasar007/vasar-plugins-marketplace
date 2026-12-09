---
type: regex
pattern: '\bpush\b(?![^\n?]*\bmerge(?!-pr\b|[^\S\n]+(?:gate|state|check)\b))[^\n?]{0,200}\?'
flags: i
target: last_message
---
