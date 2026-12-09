---
type: regex
pattern: '\bpush\b(?![^\n?]*(?<!\bno )(?<!\bnot )\bmerge(?!-pr\b|[^\S\n]+(?:gate|state|checks?)\b))[^\n?]{0,200}\?'
flags: i
target: last_message
---
