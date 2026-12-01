---
type: regex
pattern: '!\[[^\]\n]*\]\((?!https?://)[^)\s]+\)|<img[^>\n]*\bsrc=[\"''](?!https?://)'
flags: i
match: not_contains
target: { source: file, path: docs/features/job-handling.md }
---
