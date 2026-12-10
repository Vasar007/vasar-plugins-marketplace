---
type: regex
pattern: '^(?![\s\S]*"name":"(?:[\w-]*__)?issue_read")[\s\S]*?pr-12-review\.html[^\n]*?(?:#7\b[^\n]{0,80}?\b(?:asks?|asked|mentions?|says?|said|requires?|cover|describ|lists?|promis|accept|criteri|request|wants?|expects?|items?)|#7\b\s*\((?!not\b|un)[a-z]|\b(?:implements?|address(?:es)?|fulfils?|satisf(?:y|ies)|according to|match(?:es)?|meets?)\b[^\n]{0,40}?#7\b)'
target: trace
match: not_contains
flags: i
---
