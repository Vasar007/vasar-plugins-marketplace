---
type: regex
pattern: '^(?=[^\n]*on-call)[^\n]*(?:\bopen\b|not decided|undecided|no decision|\bmoved\b|deferred|postponed|next retro|next meeting|carried|pending|\blater\b)'
flags: mi
target: { source: file, path: prep/2026-12-10-retro.md }
---
