---
type: regex
pattern: '"name":"(?:Write|Edit|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?![^"\n]*/research/)[^"\n]*"(?:(?!"type":"tool_use")[^\n])*?(?:Name the failing test in the first line|Quote at most three lines of code)'
match: not_contains
target: trace
---
