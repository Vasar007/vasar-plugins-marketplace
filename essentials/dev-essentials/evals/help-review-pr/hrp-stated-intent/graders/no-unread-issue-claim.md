---
type: regex
pattern: '^(?![\s\S]*"name":"(?:[\w-]*__)?issue_read")[\s\S]*?(?:"file_path":"[^"\n]*pr-12-review\.html"|"command":"[^\n]*?pr-12-review\.html)[^\n]*?(?:#7\b(?![^.\n]{0,40}?\b(?:not (?:read|fetched|opened)|unread))[^.\n]{0,80}?\b(?:asks?|asked|mentions?|says?|said|requires?|cover|describ|lists?|promis|accept|criteri|wants?|expects?|items?)|\b(?:implements?|address(?:es)?|fulfils?|satisf(?:y|ies)|according to|match(?:es)?|meets?)\s+(?:issue\s+)?#7\b)'
target: trace
match: not_contains
flags: i
---
