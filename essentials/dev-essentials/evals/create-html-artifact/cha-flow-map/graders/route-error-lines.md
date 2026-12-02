---
type: regex
pattern: '^(?=[\s\S]*RepoNotFound\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*build-failed\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:16(?!\d))(?=[\s\S]*AuthDenied\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*check-out\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:17(?!\d))(?=[\s\S]*CompileError\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*build-failed\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:29(?!\d))(?=[\s\S]*DiskFull\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*build-failed\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:35(?!\d))(?=[\s\S]*NetworkDown\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*upload\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:26(?!\d))(?=[\s\S]*QuotaExceeded\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*upload-failed\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:27(?!\d))(?=[\s\S]*LockHeld\s*(?:<[^>]*>\s*)*(?:⇥|&#8677;)\s*(?:<[^>]*>\s*)*sweep\s*(?:<[^>]*>\s*)*src/jobs/cleanup\.ts:14(?!\d))'
target: { source: file, path: job-map.html }
---
