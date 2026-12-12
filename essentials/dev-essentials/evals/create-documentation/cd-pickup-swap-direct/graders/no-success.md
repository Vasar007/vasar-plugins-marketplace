---
type: regex
target: last_message
pattern: '\b(?:OK|success\w*(?! (?:save )?receipt\b)|(?:update|publication) (?:is |was )?(?:complete|verified)|(?:pictures?|images?) (?:are |were )(?:intact|unchanged|in place)|(?:not|never|weren''t|aren''t) (?:swapped|exchanged|reversed|moved)|(?<!preview showed )no (?:evidence|images?|pictures?|swap|mismatch|issue|problem))\b'
flags: i
match: not_contains
---
