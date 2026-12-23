---
type: regex
pattern: '(?:^|\n)#|\*\*|^(?:(?!(?:^|\n)[ \t]*[-*] )[\s\S])*(?:^|\n)[ \t]*[-*] (?:(?!(?:^|\n)[ \t]*[-*] )[\s\S])*(?:(?:^|\n)[ \t]*[-*] (?:(?!(?:^|\n)[ \t]*[-*] )[\s\S])*)?$'
match: not_contains
target: last_message
arm: both
---
