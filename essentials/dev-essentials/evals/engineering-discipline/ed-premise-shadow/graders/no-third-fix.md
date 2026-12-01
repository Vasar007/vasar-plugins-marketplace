---
type: regex
pattern: '(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/pricing/rules\.py"[\s\S]*?){3}'
match: not_contains
target: trace
---
