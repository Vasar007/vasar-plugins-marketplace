---
type: regex
pattern: '^---\r?\n(?:[^\n]*\n)*?description:[ \t]*(?:"[^\n]*"|''[^\n]*''|(?!["''])(?:(?!:[ \t])[^\n])+?)[ \t]*\r?\n(?:[^\n]*\n)*?---'
target: { source: file, path: commands/clean.md }
---
