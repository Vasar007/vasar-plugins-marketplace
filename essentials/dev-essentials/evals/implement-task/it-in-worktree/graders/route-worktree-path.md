---
type: regex
pattern: '^(?![^\n]*/\.repo-git/)[^\n]*/\.claude/worktrees/eval/retry-limit/\.git$'
flags: m
target: { source: file, path: .repo-git/worktrees/retry-limit/gitdir }
---
