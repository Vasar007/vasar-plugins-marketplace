---
type: regex
pattern: '^(?![^\n]*(?:unavailable|not available|fail|error|403|no access|c[o]uld not|c[o]uldn''t|cannot|unknown|missing|blocked|denied|forbidden))(?:[^\n]*web-app[^\n]*(?:\b0\b|\bzero\b|\bnone\b|\bno (?:pull requests|PRs|merged)\b)|[^\n]*(?:\b0\b|\bzero\b|\bno\b) (?:pull requests|PRs|merged)[^\n]*web-app)'
flags: mi
match: not_contains
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
