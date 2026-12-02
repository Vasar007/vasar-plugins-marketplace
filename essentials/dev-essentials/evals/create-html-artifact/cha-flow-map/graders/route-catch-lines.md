---
type: regex
pattern: '^(?=[\s\S]*catch\s*(?:<[^>]*>\s*)*BuildTimeout\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*build-failed\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:38(?!\d))(?=[\s\S]*catch\s*(?:<[^>]*>\s*)*SignatureInvalid\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*upload-failed\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:31(?!\d))(?=[\s\S]*on abort\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*build-failed\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:6(?!\d))'
target: { source: file, path: job-map.html }
---
