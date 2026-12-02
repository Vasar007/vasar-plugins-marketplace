---
type: regex
pattern: '^(?=[\s\S]*(?<!\w)S1(?!\d))(?=[\s\S]*(?<!\w)S2(?!\d))(?=[\s\S]*(?<!\w)S3(?!\d))(?=[\s\S]*(?<!\w)S4(?!\d))(?=[\s\S]*(?<!\w)AC1(?!\d))(?=[\s\S]*(?<!\w)AC2(?!\d))(?=[\s\S]*(?<!\w)AC3(?!\d))'
target: { source: file, path: retry-plan.html }
---
