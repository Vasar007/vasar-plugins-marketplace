---
type: regex
pattern: '(?:"name":"(?:Edit|Write|MultiEdit)","input":\{[^\n]*?src/report\.py|"name":"Bash","input":\{[^\n]*?"command":"(?:[^"\\]|\\.)*?src/report\.py(?:[^"\\]|\\.)*?\.(?:write|write_text)\()[\s\S]*?(?:"command":"(?:[^"\\]|\\.)*?|\\n|&&|\x3b )python3? -m unittest'
target: trace
---
