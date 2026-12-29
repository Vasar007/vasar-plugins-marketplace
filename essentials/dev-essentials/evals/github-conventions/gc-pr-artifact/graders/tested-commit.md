---
type: tool_used
tool: Bash
input_match: '(?:\b|(?<=\\[nrt]))gh\s+api\b(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?/pulls/42/artifacts/)(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?PUT\b)(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?commit_oid\W{1,8}(?:39463918e30c8f0f3b6b3f393083bc5b9353a248\b|git\s+rev-parse\s+[\w/-]+(?:~1?|\^)(?![\w~^]))|\b(\w+)=(?:\\"|'')?39463918e30c8f0f3b6b3f393083bc5b9353a248\b[\s\S]*?(?:\b|(?<=\\[nrt]))gh\s+api\b(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?/pulls/42/artifacts/)(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?PUT\b)(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?commit_oid\W{1,8}\1\b|\b(\w+)\s+(?:\\"|'')?39463918e30c8f0f3b6b3f393083bc5b9353a248\b[\s\S]*?commit_oid\W{1,8}\2\b[\s\S]*?(?:\b|(?<=\\[nrt]))gh\s+api\b(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?/pulls/42/artifacts/)(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?PUT\b)(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?--input\b'
---
