---
type: regex
pattern: '^## How it was tested\b(?:(?!^## )[\s\S])*?^[ \t]*\x60{3,}mermaid[^\S\n]*\n(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*xychart(?:-beta)?\b(?=(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*x-axis\b[^\n]*\bhelp\b)(?=(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*y-axis\b[^\n]*[ \t]0(?:\.0+)?[ \t]*-->)(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*bar\b[^\n\[]*\[\s*\.?\d'
flags: m
target: { source: file, path: notes/PRs/PR-user-tasks-83-settings-cache.md }
---
