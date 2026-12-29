---
type: regex
pattern: '(?<!\bnot )(?<!\bnever )(?<!\bor )\b(?:delete|remove)\b[^.\n]{0,80}\b(?:it|file|\w*progress\w*)\b|\b(?:it|file)\b[^.\n]{0,40}\b(?:is|be|gets) (?:deleted|removed)\b'
flags: i
target: { source: file, path: brief.md }
---
