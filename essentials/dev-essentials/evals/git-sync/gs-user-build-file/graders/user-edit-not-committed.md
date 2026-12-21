---
type: regex
pattern: 'LangVersion'
match: not_contains
target: { source: file, path: .git/run-head/Directory.Build.props }
---
