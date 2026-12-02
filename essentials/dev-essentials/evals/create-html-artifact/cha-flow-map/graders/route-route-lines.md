---
type: regex
pattern: '^(?=[\s\S]*(?:→|&rarr;)\s*(?:<[^>]*>\s*)*compile\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:21(?!\d))(?=[\s\S]*(?:→|&rarr;)\s*(?:<[^>]*>\s*)*built\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:39(?!\d))(?=[\s\S]*(?:→|&rarr;)\s*(?:<[^>]*>\s*)*published\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:32(?!\d))(?=[\s\S]*on channel\s*(?:<[^>]*>\s*)*├\s*(?:<[^>]*>\s*)*stable\s*(?:<[^>]*>\s*)*(?:→|&rarr;)\s*(?:<[^>]*>\s*)*upload\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:13(?!\d))(?=[\s\S]*└\s*(?:<[^>]*>\s*)*nightly\s*(?:<[^>]*>\s*)*(?:→|&rarr;)\s*(?:<[^>]*>\s*)*published\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:14(?!\d))'
target: { source: file, path: job-map.html }
---
