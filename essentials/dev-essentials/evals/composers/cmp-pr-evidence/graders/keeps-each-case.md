---
type: regex
pattern: '^(?=[\s\S]*\|\s*Next on page 1\s*\|)(?=[\s\S]*\|\s*Next on page 2\s*\|)(?=[\s\S]*\|\s*Next on the last page\s*\|)(?=[\s\S]*\|\s*Back on page 1\s*\|)(?=[\s\S]*\|\s*Filter on page 3\s*\|)(?=[\s\S]*\|\s*New sort order on page 3\s*\|)'
target: { source: file, path: notes/PRs/PR-user-bugs-12-next-page.md }
---
