---
type: regex
pattern: '(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/loyalty\.py"|"command":"(?:[^"\\]|\\.)*?(?:(?:\\[nrt]|\b)(?:sed|perl)\s+(?!-n\b)(?:[^"\\]|\\.)*?app/loyalty\.py|>\s*app/loyalty\.py|(?:\\[nrt]|\b)(?:cp|mv)\s+\S+\s+app/loyalty\.py|app/loyalty\.py(?:[^"\\]|\\.)*?(?:\.write\(|write_text\()))[\s\S]*?(?:(?:FAIL|ERROR): test_|FAILED \(|FAILED [\w/.-]+\.py::|AssertionError)'
target: trace
---
