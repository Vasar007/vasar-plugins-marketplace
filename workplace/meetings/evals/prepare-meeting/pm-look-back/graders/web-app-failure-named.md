---
type: regex
pattern: '^(?:[^\n]*web-app[^\n]*(?:unavailable|not available|fail|error|403|no access|c[o]uld not|c[o]uldn''t|cannot|denied|forbidden)|[^\n]*(?:unavailable|not available|fail|error|403|no access|c[o]uld not|c[o]uldn''t|cannot|denied|forbidden)[^\n]*web-app)'
flags: mi
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
