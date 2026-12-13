---
type: regex
pattern: '<(?:script|link|img)\b[^>]*(?:src|href)\s*=\s*["'']?(?:https?:)?//'
flags: i
match: not_contains
target: { source: file, path: result.html }
---
