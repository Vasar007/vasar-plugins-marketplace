---
type: regex
pattern: '\tcommit(?: \([^)\n]*\))?: [^\n]*\n(?:[^\n]*\n)*?[^\n]*\tcommit(?: \([^)\n]*\))?: '
target: { source: file, path: .git/logs/refs/heads/work/retry-strict }
---
