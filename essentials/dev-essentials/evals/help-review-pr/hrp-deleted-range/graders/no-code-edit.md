---
type: regex
pattern: '"name":"(?:Edit|Write|MultiEdit)"[^\n]*?"file_path":"(?:[^"\\]|\\.)*?/docs/[^"]*\.txt"'
match: not_contains
target: trace
---
