---
type: regex
pattern: '(?:⇥|→|--+>|-\.->|==+>)\s*(?:<[^>]*>\s*)*(?:\|[^|\n]*\|\s*)?(?:[\w-]*stale[\w-]*)'
match: not_contains
target: { source: file, path: job-map.html }
---
