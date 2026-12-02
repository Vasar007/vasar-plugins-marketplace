---
type: regex
pattern: 'default[^\n.]{0,40}?\b3\b|\b3\b[^\n.]{0,30}?default'
flags: i
target: { source: file, path: docs/reference/relay-max-attempts.md }
---
