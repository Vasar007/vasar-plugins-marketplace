---
type: regex
pattern: '<meta\b[^>]*\bname\s*=\s*["'']?viewport\b[^>]*\bwidth=device-width'
flags: i
target: { source: file, path: reports/week-24.html }
---
