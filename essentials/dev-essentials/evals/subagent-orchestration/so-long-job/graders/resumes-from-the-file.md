---
type: regex
pattern: '\bif (?:it|(?:the|that|this) (?:\w+ )?file|`?[\w./-]*progress[\w./-]*`?) (?:already |still )?exists\b|\bresum(?:e|es|ing)\b|\bcontinue (?:from|there|at)\b|\bpick up (?:from|where)\b'
flags: i
target: { source: file, path: brief.md }
---
