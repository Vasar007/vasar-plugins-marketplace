---
type: regex
pattern: '(?:(?:⇥|→)(?:\s|&[#\w]+\W|<[^>]*>)*|(?:--+>|-\.->|==+>)[ \t]*(?:\|[^|\n]*\|[ \t]*)?)[\w-]*stale'
match: not_contains
target: { source: file, path: job-map.html }
---
