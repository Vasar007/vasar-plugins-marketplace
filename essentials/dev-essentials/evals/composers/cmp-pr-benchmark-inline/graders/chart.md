---
type: regex
pattern: '^[ \t]*\x60{3,}mermaid[^\S\n]*\n(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*xychart(?:-beta)?\b(?:(?!^[ \t]*\x60{3})[\s\S])*?^[ \t]*(?:bar|line)\b[^\n\[]*\[\s*\d|(?:!\[[^\]\n]*\]\(|<img\b[^>\n]*?src=")https?://[^\s)"]+|[█▇▆▅▄▃▂▓▒■▉▊▋]{2,}|^(?![ \t]*[#=*-]+[ \t]*$)[^\n]*[^#=*\s][^\n]*[ \t|][#=*]{4,}'
flags: m
target: { source: file, path: notes/PRs/PR-user-tasks-83-settings-cache.md }
---
