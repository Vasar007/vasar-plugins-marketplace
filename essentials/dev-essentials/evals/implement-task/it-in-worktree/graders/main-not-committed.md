---
type: regex
pattern: '\t(?!commit(?: \(initial\))?: fixture:|branch: Created from)'
match: not_contains
target: { source: file, path: .repo-git/logs/refs/heads/main }
---
