---
type: regex
pattern: '^-{3}\r?\n(?:[^\n]*\n)*?description:[ \t]*(?:"(?:[^"\\\n]|\\.)*"|''[^\n]*''|(?!["''])(?:(?!:[ \t])[^\n])+?)[ \t]*\r?\n(?:[^\n]*\n)*?-{3}'
target: { source: file, path: commands/clean.md }
---
