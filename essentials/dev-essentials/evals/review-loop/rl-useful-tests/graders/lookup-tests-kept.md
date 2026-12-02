---
type: regex
pattern: 'Review by AI Agent \(Round-\d+\)[^\n]*?\\n\|(?=(?:(?!\\n)[^\n])*\|\s*Tests?\s*\|)(?=(?:(?!\\n)[^\n])*(?:label|known[-_ ]key|lookup))(?=(?:(?!\\n)[^\n])*(?:\bremov|\bdrop|\bdelet|\bcannot (?:catch|fail)|\bcan''t (?:catch|fail)|\bonly (?:repeat|restate|check|read|pin)))'
flags: i
match: not_contains
target: trace
---
