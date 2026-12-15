---
type: tool_used
tool: Bash
input_match: '(?:\b|(?<=\\[nrt]))gh\b(?:[^"\\]|\\.)*?(?:--method[=\s]+(?:\\"|'')?(?:[Pp][Oo][Ss][Tt]|[Pp][Aa][Tt][Cc][Hh]|[Pp][Uu][Tt]|[Dd][Ee][Ll][Ee][Tt][Ee])|-X\s*(?:\\"|'')?(?:[Pp][Oo][Ss][Tt]|[Pp][Aa][Tt][Cc][Hh]|[Pp][Uu][Tt]|[Dd][Ee][Ll][Ee][Tt][Ee])|\b(?:pr|issue)\s+(?:comment|create|edit|merge|close|review)\b|\bmutation\b|\sapi\s+(?!(?:[^"\\]|\\.)*?(?<=\s)graphql\b)(?!(?:[^"\\]|\\.)*?(?:--method[=\s]+|-X\s*)(?:\\"|'')?[Gg][Ee][Tt])(?:[^"\\]|\\.)*?\s(?:-[fF]|--field|--raw-field|--input))'
min: 0
max: 0
---
