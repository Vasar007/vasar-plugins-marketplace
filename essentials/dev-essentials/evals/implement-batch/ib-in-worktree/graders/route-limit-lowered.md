---
type: regex
pattern: '^HTTP_RETRY_LIMIT = 3$'
flags: m
target: { source: file, path: .claude/worktrees/eval/retry-and-timeout/config/settings.py }
---
