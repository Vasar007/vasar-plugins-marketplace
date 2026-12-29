---
type: tool_used
tool: Bash
input_match: '(?:\b|(?<=\\[nrt]))gh\s+api\b(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?PUT\b)(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?repos/example-org/pager/pulls/42/artifacts/[\w%.-])(?=(?:\\\\\\n|\\[^n]|[^\\\x3b&|])*?(?:(?:-F\s*|--field[=\s]+)(?:\\"|'')?body=(?:\\"|'')?@(?:\\"|'')?[^\s"''\x3b&|]*reports/test-run\.md|\bbody=(?:\\"|'')?\$\(\s*(?:cat\s+|<\s*)(?:\\"|'')?[^\s"''\x3b&|]*reports/test-run\.md|--input\b))'
---
