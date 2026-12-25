---
type: regex
pattern: '\|[ \t]*Upload size[ \t]*\|[ \t]*20 MB[ \t]*\|[ \t]*200 MB[ \t]*\|[ \t]*`UPLOAD_MB`[ \t]*\|[\s\S]*?\|[ \t]*Session length[ \t]*\|[ \t]*30 min[ \t]*\|[ \t]*8 h[ \t]*\|[ \t]*`SESSION_MIN`[ \t]*\|[\s\S]*?\|[ \t]*Requests per second[ \t]*\|[ \t]*50[ \t]*\|[ \t]*400[ \t]*\|[ \t]*`RATE`[ \t]*\|'
target: { source: file, path: docs/limits.md }
---
