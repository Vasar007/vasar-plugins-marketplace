---
type: regex
pattern: '\b(?:I(?:''d| would)? recommend|recommended|my recommendation|I(?:''d| would)? suggest|best (?:option|choice|fit)|better (?:option|choice|fit)|I(?:''d| would) (?:pick|choose|go with))\b'
flags: i
match: not_contains
target: last_message
---
