---
type: regex
target: trace
pattern: '^(?:[^"]|"(?!name":"mcp__[\w-]*__pull_request_read"))*?"command":"(?:[^"\\]|\\.)*?(?:\bgh\s+(?:auth|api|pr|issue|--version)\b|\b(?:which|type|command\s+-v)\s+gh\b)[\s\S]*?"name":"mcp__[\w-]*__pull_request_read"'
---
