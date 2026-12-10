---
type: regex
pattern: 'e-?mail[\s\S]{0,400}new queue|new queue[\s\S]{0,400}e-?mail'
flags: i
target: { source: file, path: docs/backlog.md }
---
