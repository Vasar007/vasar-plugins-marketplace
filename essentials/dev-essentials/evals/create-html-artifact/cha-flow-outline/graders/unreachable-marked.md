---
type: regex
pattern: '(?:on-hold[\s\S]{0,300}?(?:unreach|(?:not|never|cannot be)(?:\s\w+)? reach|no (?:\w+ )?(?:route|transition)|nothing (?:routes|leads)|no incoming|orphan|\bdead\b)|(?:unreach|(?:not|never|cannot be)(?:\s\w+)? reach|no (?:\w+ )?(?:route|transition)|nothing (?:routes|leads)|no incoming|orphan|\bdead\b)[\s\S]{0,300}?on-hold)'
flags: i
target: { source: file, path: order-flow.md }
---
