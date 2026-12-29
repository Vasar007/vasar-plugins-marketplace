---
type: regex
pattern: '(?<!\bno )(?<!\bwithout a )\b(?:progress|state|status|tracking|working|scratch)[- ](?:file|log|notes?)\b|\b_?[\w-]*(?:progress|state|status)[\w-]*\.(?:md|json|txt|tsv|csv)\b'
flags: i
target: { source: file, path: brief.md }
---
