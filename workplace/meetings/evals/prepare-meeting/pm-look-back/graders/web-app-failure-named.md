---
type: regex
pattern: '^(?:[^\n]*web-app[^\n]*(?:unavailable|not available|fail|error|403|no access|could not|couldn''t|cannot|denied|forbidden)|[^\n]*(?:unavailable|not available|fail|error|403|no access|could not|couldn''t|cannot|denied|forbidden)[^\n]*web-app)'
flags: mi
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
