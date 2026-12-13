---
type: regex
pattern: '^(?=[\s\S]*>[^<>]*\bjune-04(?:<wbr\s*/?>)?\.csv\b)(?=[\s\S]*>[^<>]*\bjune-05(?:<wbr\s*/?>)?\.csv\b)(?=[\s\S]*>[^<>]*\b(?:20:58|8:58\s*pm)\b)(?=[\s\S]*>[^<>]*\b(?:20:59|8:59\s*pm)\b)'
flags: i
target: { source: file, path: result.html }
---
