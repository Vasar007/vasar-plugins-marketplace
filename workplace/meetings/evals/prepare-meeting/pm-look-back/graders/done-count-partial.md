---
type: regex
pattern: '^[^\n]*\b50\b[^\n]*(?:\b(?:partial|truncated|capped|incomplete|limit|at least|or more|cut (?:off|short)|not complete)\b|\btop:? 50\b)|^[^\n]*(?:\b(?:partial|truncated|capped|incomplete|limit|at least|cut (?:off|short))\b|\btop:? 50\b)[^\n]*\b50\b|\b50\+'
flags: mi
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
