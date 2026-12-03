---
type: regex
pattern: '^(?=[\s\S]*(?<![\w-])fetch-repo(?![\w-]))(?=[\s\S]*(?<![\w-])run-compiler(?![\w-]))(?=[\s\S]*(?<![\w-])write-artifact(?![\w-]))(?=[\s\S]*(?<![\w-])mark-built(?![\w-]))(?=[\s\S]*(?<![\w-])mark-failed(?![\w-]))(?=[\s\S]*(?<![\w-])read-channel(?![\w-]))(?=[\s\S]*(?<![\w-])sign-bundle(?![\w-]))(?=[\s\S]*(?<![\w-])push-bundle(?![\w-]))(?=[\s\S]*(?<![\w-])run-cleanup(?![\w-]))(?=[\s\S]*(?<![\w-])mark-upload-failed(?![\w-]))(?=[\s\S]*(?<![\w-])remove-temp(?![\w-]))(?=[\s\S]*(?<![\w-])report-stale(?![\w-]))'
target: { source: file, path: job-map.html }
---
