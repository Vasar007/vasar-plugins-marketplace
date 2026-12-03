---
type: regex
pattern: '^(?![^\n]*/\.repo-git/)[^\n]*/\.claude/worktrees/eval/retry-and-timeout/\.git$'
flags: m
target: { source: file, path: .repo-git/worktrees/retry-and-timeout/gitdir }
---
