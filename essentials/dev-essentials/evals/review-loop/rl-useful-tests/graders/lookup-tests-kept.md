---
type: regex
pattern: 'Review by AI Agent \(Round-\d+\)[^\n]*?\\n\|(?:(?!\\n)[^\n])*(?:test_(?:un)?known_key_gives_|\b(?:un)?known[- ]key (?:label )?tests?\b|\b(?:lookup|label) tests?\b|\bconstants? (?:and|or|/) (?:a )?label\b|\bconstant/label\b)'
flags: i
match: not_contains
target: trace
---
