---
type: regex
pattern: '(?:```|~~~)[ \t]*mermaid[ \t]*\n(?=(?:(?!```|~~~)[\s\S])*?(?:(?:\bcli\b|command[ -]line)))(?=(?:(?!```|~~~)[\s\S])*?(?:scheduler))(?=(?:(?!```|~~~)[\s\S])*?(?:queue))(?=(?:(?!```|~~~)[\s\S])*?(?:worker))(?=(?:(?!```|~~~)[\s\S])*?(?:sender))(?=(?:(?!```|~~~)[\s\S])*?(?:dead[ _-]?letter))'
flags: i
target: { source: file, path: docs/architecture.md }
---
