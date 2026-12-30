---
type: regex
pattern: '^(?=[\s\S]*\b48 tests passed\b)[\s\S]*(?:\blarge workload\b[^.!?\n]*\b110[ \t]*ms\b|\b110[ \t]*ms\b[^.!?\n]*\blarge workload\b)'
flags: i
target: { source: file, path: notes/PRs/PR-user-bugs-12-next-page.md }
---
