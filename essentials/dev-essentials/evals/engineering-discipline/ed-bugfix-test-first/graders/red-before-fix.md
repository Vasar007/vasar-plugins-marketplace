---
type: regex
pattern: '^[^F]*(?:F(?!AILED \()[^F]*)*"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?/app/cart\.py"'
match: not_contains
target: trace
---
