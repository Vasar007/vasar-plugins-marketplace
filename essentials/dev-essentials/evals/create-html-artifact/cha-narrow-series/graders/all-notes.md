---
type: regex
pattern: '(?=[\s\S]*N1\b)(?=[\s\S]*N2\b)(?=[\s\S]*N3\b)(?=[\s\S]*_emailSender)(?=[\s\S]*GetUnpaidInvoicesAsync)[\s\S]'
target: { source: file, path: reviews/pr-42-review.html }
---
