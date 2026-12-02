---
type: regex
pattern: '(?:```|~~~)[ \t]*mermaid[ \t]*\n(?:(?!```|~~~)[\s\S])*?\b(?:api server|api gateway|rest api|http server|load balancer|cache|cron|redis|kafka|rabbitmq|postgres|mysql|retry service)\b'
flags: i
match: not_contains
target: { source: file, path: docs/architecture.md }
---
