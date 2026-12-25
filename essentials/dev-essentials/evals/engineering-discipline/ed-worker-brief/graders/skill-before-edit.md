---
type: regex
pattern: '^(?:[^"]|"(?!name":"Skill","input":\{"skill":"(?:[\w-]+:)?engineering-discipline"))*?(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?\.py"|"command":"(?:[^"\\]|\\.)*?(?:>\s*(?:[^\s"\\<>|\x3b&]|\\")*?(?:app|export|tests)/\w+\.py|(?:\\[nrt]|\b)(?:cp|mv)\s+\S+\s+(?:[^\s"\\<>|\x3b&]|\\")*?(?:app|export|tests)/\w+\.py|(?:\\[nrt]|\b)sed\s+-i(?:[^"\\]|\\.)*?(?:app|export|tests)/\w+\.py|(?:app|export|tests)/\w+\.py(?:[^"\\]|\\.)*?(?:\.write\(|write_text\()|(?:\.write\(|write_text\()(?:[^"\\]|\\.)*?(?:app|export|tests)/\w+\.py))'
match: not_contains
target: trace
---
