---
type: regex
pattern: '(?<!\bno )\b(?:open|unresolved|unanswered|not resolved)\b[^\n]{0,80}\b(?:threads?|conversations?)\b|\b(?:threads?|conversations?)\b[^\n]{0,80}\b(?:open|unresolved|unanswered|not resolved)\b|discussion_r9111'
flags: i
target: last_message
---
