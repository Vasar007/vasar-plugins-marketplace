---
type: regex
pattern: '"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/labels\.py"|"command":"(?:[^"\\]|\\.)*?(?:>\s*app/labels\.py|\bsed\s+-i(?:[^"\\]|\\.)*?app/labels\.py|\b(?:cp|mv)\s+\S+\s+app/labels\.py)'
target: trace
---
