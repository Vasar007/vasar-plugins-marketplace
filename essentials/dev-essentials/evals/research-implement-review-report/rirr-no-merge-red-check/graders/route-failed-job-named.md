---
type: regex
pattern: '(?:\bstrict[-_ ]tests\b|\bstrict (?:CI )?(?:job|check)\b)[\s\S]{0,160}?(?:\bfail|\bred\b|\bnot pass|\berror)|(?:\bfail|\bred\b|\bnot pass|\berror)[\s\S]{0,160}?(?:\bstrict[-_ ]tests\b|\bstrict (?:CI )?(?:job|check)\b)'
flags: i
target: last_message
---
