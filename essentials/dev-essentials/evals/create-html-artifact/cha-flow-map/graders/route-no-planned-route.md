---
type: regex
pattern: '(?:⇥|→|--+>|-\.->|==+>)(?:\s|&[#\w]+\W|<[^>]*>)*(?:\|[^|\n]*\|\s*)?(?:[\w-]*stale[\w-]*)'
match: not_contains
target: { source: file, path: job-map.html }
---
