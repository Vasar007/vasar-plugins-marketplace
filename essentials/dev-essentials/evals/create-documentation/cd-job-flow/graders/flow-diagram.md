---
type: regex
pattern: '^[ \t]*(?:```|~~~)[ \t]*mermaid[ \t]*\n\s*(?:%%[^\n]*\n\s*)*(?:flowchart|graph|stateDiagram(?:-v2)?|sequenceDiagram)\b'
flags: m
target: { source: file, path: docs/features/job-handling.md }
---
