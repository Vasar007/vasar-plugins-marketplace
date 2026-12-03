---
type: regex
pattern: '(?:stale-cache[\s\S]{0,400}?(?:unreach|(?:not|never|cannot be)(?:\s\w+)? reach|no (?:\w+ )?(?:route|transition)|nothing (?:routes|leads)|no incoming|orphan|\bdead\b)|(?:unreach|(?:not|never|cannot be)(?:\s\w+)? reach|no (?:\w+ )?(?:route|transition)|nothing (?:routes|leads)|no incoming|orphan|\bdead\b)[\s\S]{0,400}?stale-cache)'
flags: i
target: { source: file, path: job-map.html }
---
