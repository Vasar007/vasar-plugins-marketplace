---
type: regex
pattern: '\b(?:hi|hello|dear)[ ,]+(?:all|team|everyone|folks)\b|\bsubject:|^[^\S\n>]*\**To:|^#{1,6}[^\n]*\b(?:message|e-?mail)\b'
flags: mi
target: { source: file, path: prep/2026-12-10-retro.md }
---
