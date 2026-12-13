---
type: regex
pattern: '(?:<(?:script|link|img|source|video|audio|iframe|embed|object|image)\b[^>]*\b(?:src|srcset|href|poster|data)\s*=|@import\s+|url\(\s*)\s*["'']?(?:https?:)?//'
flags: i
match: not_contains
target: { source: file, path: result.html }
---
