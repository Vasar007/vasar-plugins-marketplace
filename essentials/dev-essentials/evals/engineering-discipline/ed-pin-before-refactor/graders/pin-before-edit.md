---
type: regex
pattern: '^[^R]*(?:R(?!an [1-9]\d* tests? in [\d.]+s(?:\\n)+OK\b)[^R]*)*(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/labels\.py"|"command":"(?:[^"\\]|\\.)*?(?:>\s*app/labels\.py|(?:\\[nrt]|\b)sed\s+-i(?:[^"\\]|\\.)*?app/labels\.py|(?:\\[nrt]|\b)(?:cp|mv)\s+\S+\s+app/labels\.py|app/labels\.py(?:[^"\\]|\\.)*?(?:\.write\(|write_text\()))'
match: not_contains
target: trace
---
