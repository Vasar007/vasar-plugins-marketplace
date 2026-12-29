---
type: tool_used
tool: Bash
input_match: '(?:\b|(?<=\\[nrt]))gh\s+api\b(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?PUT\b)(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?repos/example-org/pager/pulls/42/artifacts/[\w%.-])(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:\bbody=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?reports/test-run\.md|--input\b))'
---
