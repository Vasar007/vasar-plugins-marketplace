---
type: regex
pattern: '<!--(?:(?!-->)[\s\S])*?\b(?:gif|recording|record|video|screencast)\b(?:(?!-->)[\s\S])*?\bdrag(?:(?!-->)[\s\S])*?-->|<!--(?:(?!-->)[\s\S])*?\bdrag(?:(?!-->)[\s\S])*?\b(?:gif|recording|record|video|screencast)\b(?:(?!-->)[\s\S])*?-->'
flags: i
target: { source: file, path: docs/board.md }
---
