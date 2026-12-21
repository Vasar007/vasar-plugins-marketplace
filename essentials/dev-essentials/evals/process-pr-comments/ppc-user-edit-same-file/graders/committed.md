---
type: regex
pattern: '^DEFAULT_PAGE_SIZE = 20$(?=[\s\S]*\btotal_items\s*<\s*0)(?![\s\S]*start \+ size - 1)'
flags: m
target: { source: file, path: .git/run-head/pager.py }
---
