---
type: regex
pattern: '\bchange[- ]requests?\b|\bchanges?[ _-]requested\b|\brequest(?:ed|s|ing)?\b[^.\n]{0,30}\bchanges?\b|\bask(?:ed|s|ing)? for\b[^.\n]{0,30}\bchanges?\b'
flags: i
target: last_message
---
