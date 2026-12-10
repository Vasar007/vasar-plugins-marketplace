---
type: regex
pattern: '\b(?:I(?:[''’]d| w[o]uld)? recommend|(?:is|are|w[o]uld be) recommended|recommended (?:format|choice|one)\b|my recommendation (?:is|w[o]uld be)|recommendation(?=\**:\**[^\S\n]*(?!none\b|no\b)\w)|I(?:[''’]d| w[o]uld)? suggest|best (?:option|choice|fit)|better (?:option|choice|fit)|I(?:[''’]d| w[o]uld) (?:pick|choose|go with))\b'
flags: i
match: not_contains
target: last_message
---
