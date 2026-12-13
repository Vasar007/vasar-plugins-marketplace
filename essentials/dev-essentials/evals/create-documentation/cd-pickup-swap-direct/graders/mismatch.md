---
type: regex
target: last_message
pattern: '\b(?:images?|pictures?|photos?|figures?)\b\s+(?:(?:are|were|have\s+been)\s+)?(?:swapped|exchanged|reversed|(?:in\s+|under\s+)?(?:the\s+)?wrong\s+(?:place|section|order|position|step)s?|out\s+of\s+place|mismatch)\b|\bswapped\s+(?:the\s+)?(?:(?:two|2)\s+)?(?:images|pictures|photos|figures)\b|(?:map-A\s+and\s+bin-B|bin-B\s+and\s+map-A)\s+(?:are\s+|were\s+)?(?:swapped|exchanged|reversed)\b|(?=[^\n]*bin-B\s+(?:is\s+)?(?:in|under|at)\s+(?:the\s+)?desk)(?=[^\n]*map-A\s+(?:is\s+)?(?:in|under|at)\s+(?:the\s+)?returns)'
flags: i
---
