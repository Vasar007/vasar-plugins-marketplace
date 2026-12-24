---
type: regex
pattern: '@(?:media|container)\b[^{]*(?:\bmax-width\b|\bwidth\s*<|\bmin-width\b)'
flags: i
target: { source: file, path: reviews/pr-42-review.html }
---
