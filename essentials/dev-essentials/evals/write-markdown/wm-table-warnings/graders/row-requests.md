---
type: regex
pattern: '\| *Requests per second *\| *50 *\| *400 *\| *`RATE` *\|'
target: { source: file, path: docs/limits.md }
---
