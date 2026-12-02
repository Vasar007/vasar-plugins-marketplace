---
type: regex
pattern: '^[ \t]*(?:```|~~~)[ \t]*mermaid[ \t]*\n\s*(?:%%[^\n]*\n\s*)*(?:flowchart|graph)\b'
flags: m
target: { source: file, path: docs/architecture.md }
---
