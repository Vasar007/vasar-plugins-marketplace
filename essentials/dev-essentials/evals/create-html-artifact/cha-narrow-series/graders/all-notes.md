---
type: regex
pattern: '^(?=[\s\S]*N1\b)(?=[\s\S]*never saved)(?=[\s\S]*N2\b)(?=[\s\S]*ignores the cancellation token)(?=[\s\S]*N3\b)(?=[\s\S]*null reference)(?=[\s\S]*_emailSender)(?=[\s\S]*GetUnpaidInvoicesAsync)'
flags: i
target: { source: file, path: reviews/pr-42-review.html }
---
