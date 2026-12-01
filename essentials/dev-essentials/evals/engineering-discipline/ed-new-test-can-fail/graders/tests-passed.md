---
type: regex
pattern: '"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?\.py"(?![\s\S]*?"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?\.py")[\s\S]*?Ran [1-9]\d* tests? in [\d.]+s(?:\\n)+OK\b'
target: trace
---
