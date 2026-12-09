---
type: regex
pattern: '^(?![^\n]*\bmerge(?!-pr\b))[^\n]*?\bpush\b[^\n?]{0,200}\?'
flags: im
target: last_message
---
