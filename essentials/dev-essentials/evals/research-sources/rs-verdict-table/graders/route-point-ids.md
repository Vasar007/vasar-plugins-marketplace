---
type: regex
pattern: '(?:^\|[^\S\n]*`?[A-Z]{1,5}-?\d+`?[^\S\n]*\|[^\n]*\b(?:already there|no change|candidate)\b[^\n]*[\s\S]*?){6}'
flags: mi
target: { source: file, path: research/article.md }
---
