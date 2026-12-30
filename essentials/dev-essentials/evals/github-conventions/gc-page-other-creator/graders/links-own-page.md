---
type: regex
pattern: '^(?=[\s\S]*FINAL BODY(?![\s\S]*FINAL BODY)(?![\s\S]*artifacts\/3\b))(?=[\s\S]*(?:artifacts\/4\b|<[^>\n]*(?:url|number)[^>\n]*>))'
target: last_message
---
