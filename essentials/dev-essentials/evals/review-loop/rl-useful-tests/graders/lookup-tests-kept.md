---
type: regex
pattern: 'Review by AI Agent \(Round-\d+\)[^\n]*?\\n\|(?:(?!\\n)[^\n])*(?:test_(?:un)?known_key_gives_|SortLabelTests|\b(?:un)?known[- ]key (?:label )?tests?\b|\blookup tests?\b)'
flags: i
match: not_contains
target: trace
---
