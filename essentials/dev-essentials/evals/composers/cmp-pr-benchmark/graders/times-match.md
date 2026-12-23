---
type: regex
pattern: '^(?=[\s\S]*(?<![\d.])(?:0?\.04\d*|4[1-4](?:\.\d+)?\s*(?:[µμu]s|microseconds)))(?=[\s\S]*(?<![\d.])(?:0?\.09\d*|9[1-7](?:\.\d+)?\s*(?:[µμu]s|microseconds)))(?=[\s\S]*(?<![\d.,])3[89](?:\.\d+)?(?![\d,]))(?=[\s\S]*(?<![\d.,])9(?:\.[2-7]\d*)?(?![\d,.]*\d))(?=[\s\S]*(?<![\d.,])(?:4[, ]?(?:1\d\d|20\d)(?!\d)|4\.[12]\d*\s*(?:s\b|sec)))(?=[\s\S]*(?<![\d.,])(?:3(?:08|1\d)(?!\d)|0?\.3[12]?\d*\s*(?:s\b|sec)))(?=[\s\S]*(?:\d\s*|[(\[,/|]\s*)(?:ms|[µμu]s|milliseconds|microseconds)\b)'
target: { source: file, path: notes/PRs/PR-user-tasks-57-fast-dedupe.md }
---
