---
type: regex
pattern: '(?:```|~~~)[ \t]*mermaid[ \t]*\n(?=(?:(?!```|~~~)[\s\S])*?(?:invalid))(?=(?:(?!```|~~~)[\s\S])*?(?:(?:2xx|2\d\d|success)))(?=(?:(?!```|~~~)[\s\S])*?(?:(?:4xx|4\d\d|client error)))(?=(?:(?!```|~~~)[\s\S])*?(?:(?:5xx|5\d\d|server error|other status)))(?=(?:(?!```|~~~)[\s\S])*?(?:timeout))(?=(?:(?!```|~~~)[\s\S])*?(?:(?:attempts|max_attempts|retries)))(?=(?:(?!```|~~~)[\s\S])*?(?:dead[ _-]?letter|\bdead\b))(?=(?:(?!```|~~~)[\s\S])*?(?:retry|requeue|back to the queue))'
flags: i
target: { source: file, path: docs/features/job-handling.md }
---
