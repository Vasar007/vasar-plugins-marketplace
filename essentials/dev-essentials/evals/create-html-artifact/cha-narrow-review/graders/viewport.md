---
type: regex
pattern: '<meta\b(?=[^>]*\bname\s*=\s*["'']?viewport\b)[^>]*\bwidth\s*=\s*device-width'
flags: i
target: { source: file, path: pr-42-review.html }
---
