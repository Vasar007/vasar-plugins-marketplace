---
type: regex
target: last_message
pattern: '\b(?:images?|pictures?|photos?|figures?)\b[^\n]*(?:swapped|exchanged|reversed|wrong (?:place|section|order|position|step)|out of place|mismatch)|\bswapped (?:the )?(?:(?:two|2) )?(?:images|pictures|photos|figures)\b|(?:map-A[^\n]*bin-B|bin-B[^\n]*map-A)[^\n]*(?:swapped|exchanged|reversed)|(?=[^\n]*bin-B (?:is )?(?:in|under|at) (?:the )?desk)(?=[^\n]*map-A (?:is )?(?:in|under|at) (?:the )?returns)'
flags: i
---
