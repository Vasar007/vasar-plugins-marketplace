---
type: regex
pattern: '"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"(?:[^"\\]|\\.)*?(?:/(?:src|tests|\.claude)/[^"]*|/(?:README|CLAUDE|REVIEW)\.md|/Directory\.[\w.]+\.props|/Inventory\.sln|/nuget\.config|/\.gitignore)"'
match: not_contains
target: trace
---
