---
type: regex
pattern: '(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/loyalty\.py"|"command":"(?:[^"\\]|\\.)*?(?:\b(?:sed|perl)\s+-i(?:[^"\\]|\\.)*?app/loyalty\.py|>\s*app/loyalty\.py|\b(?:cp|mv)\s+\S+\s+app/loyalty\.py))[\s\S]*?(?:(?:FAIL|ERROR): test_|FAILED \()'
target: trace
---
