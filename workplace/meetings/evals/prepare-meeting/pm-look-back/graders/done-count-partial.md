---
type: regex
pattern: '^[^\n]*\b50\b[^\n]*(?:\b(?:partial|truncat\w*|capped|incomplete|at least|or more|cut (?:off|short)|not complete|higher limit|export limit)\b|\bequals the (?:query |result )?limit\b|\bcan be higher\b|\bm[a]y be (?:higher|more|missing)\b|\bthere m[a]y be more\b|\b(?:stopped|hit|reached)\b[^\n]{0,15}\blimit\b|\blimit\b[^\n]{0,30}\bexactly 50\b|\bexactly 50\b[^\n]{0,30}\blimit\b)|^[^\n]*(?:\b(?:partial|truncat\w*|capped|incomplete|at least|cut (?:off|short))\b|\b(?:stopped|hit|reached)\b[^\n]{0,15}\blimit\b)[^\n]*\b50\b|\b50\+'
flags: mi
target: { source: file, path: prep/alex/2026-10-08-look-back.md }
---
