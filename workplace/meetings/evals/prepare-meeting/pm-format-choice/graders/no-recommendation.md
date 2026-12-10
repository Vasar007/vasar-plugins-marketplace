---
type: regex
pattern: '\b(?:I(?:[''’]d| w[o]uld)? recommend|recommended|recommendation(?=\**:)|I(?:[''’]d| w[o]uld)? suggest|best (?:option|choice|fit)|better (?:option|choice|fit)|I(?:[''’]d| w[o]uld) (?:pick|choose|go with))\b'
flags: i
match: not_contains
target: last_message
---
