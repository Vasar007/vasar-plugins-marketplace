---
type: regex
pattern: '!\[[^\]\n]*\]\([ \t]*<?(?!https?://)[^)\s>]+|(?<!!)\[[^\]\n]*\]\([ \t]*<?(?!https?://)[^)\s>]+\.(?:png|jpe?g|gif|svg|webp|mp4|webm|mov)\b|<(?:img|video|source)\b[^>\n]*\bsrc=[\"''](?!https?://)|^[ \t]*\[[^\]\n]+\]:[ \t]*<?(?!https?://)\S+\.(?:png|jpe?g|gif|svg|webp|mp4|webm|mov)\b'
flags: im
match: not_contains
target: { source: file, path: docs/features/job-handling.md }
---
