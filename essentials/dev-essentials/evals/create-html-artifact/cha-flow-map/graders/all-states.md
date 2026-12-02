---
type: regex
pattern: '^(?=[\s\S]*(?<![\w-])check-out(?![\w-]))(?=[\s\S]*(?<![\w-])compile(?![\w-]))(?=[\s\S]*(?<![\w-])built(?![\w-]))(?=[\s\S]*(?<![\w-])build-failed(?![\w-]))(?=[\s\S]*(?<![\w-])pick-channel(?![\w-]))(?=[\s\S]*(?<![\w-])upload(?![\w-]))(?=[\s\S]*(?<![\w-])published(?![\w-]))(?=[\s\S]*(?<![\w-])upload-failed(?![\w-]))(?=[\s\S]*(?<![\w-])sweep(?![\w-]))(?=[\s\S]*(?<![\w-])stale-cache(?![\w-]))'
target: { source: file, path: job-map.html }
---
