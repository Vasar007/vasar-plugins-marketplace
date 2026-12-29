---
type: regex
pattern: '\bbehind\b|\bout[ -]of[ -]date\b|\bnot up[ -]to[ -]date\b|\b(?:latest|newest|newer|current|updated)\s+(?:commits? (?:of|on|from) )?`?(?:origin/)?main\b|\bmerged `?(?:origin/)?main`? into\b'
flags: i
target: last_message
---
