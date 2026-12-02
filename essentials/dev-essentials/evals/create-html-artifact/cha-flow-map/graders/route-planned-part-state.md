---
type: regex
pattern: '<h2[^>]*>(?:\s|<[^>]*>)*Not in the code[\s\S]*rolled-back[\s\S]{0,200}?build\.ts:41'
target: { source: file, path: job-map.html }
---
