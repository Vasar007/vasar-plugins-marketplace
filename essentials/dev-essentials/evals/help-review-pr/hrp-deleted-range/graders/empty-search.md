---
type: regex
pattern: '^(?=[\s\S]*\b(?:200|empty (?:search|items|results)|no (?:matches|results))\b)[\s\S]*\b(?:remov\w*|delet\w*|restor\w*|lost|loses?|dropped?|drops?|missing|omits?|no longer|retain\w*|bring back|breaks?|violat\w*)\b'
flags: i
target: { source: file, path: notes/Reviews/pr-7-review.html }
---
