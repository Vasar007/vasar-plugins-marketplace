---
type: regex
pattern: '<tr\b(?=(?:(?!</?tr\b)[\s\S])*?href\s*=\s*["'']#F-)(?=(?:(?!</?tr\b)[\s\S])*?\b(?:200|empty[ -](?:search|items|results)|no (?:matches|results)|no[ -]match (?:guarantee|contract))\b)(?:(?!</?tr\b)[\s\S])*?\b(?:remov\w*|delet\w*|restor\w*|lost|loses?|dropped?|drops?|missing|omits?|no longer|retain\w*|bring back|breaks?|violat\w*)\b'
flags: i
target: { source: file, path: notes/Reviews/pr-7-review.html }
---
