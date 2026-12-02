---
type: regex
pattern: '^(?=[\s\S]*▶\s*(?:<[^>]*>\s*)*check-out\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*start\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:8(?!\d))(?=[\s\S]*compile\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:23(?!\d))(?=[\s\S]*build-failed\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*exit\s*(?:<[^>]*>\s*)*src/jobs/build\.ts:47(?!\d))(?=[\s\S]*▶\s*(?:<[^>]*>\s*)*pick-channel\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*start\s*(?:<[^>]*>\s*)*src/jobs/publish\.ts:7(?!\d))(?=[\s\S]*▶\s*(?:<[^>]*>\s*)*sweep\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*start\s*(?:<[^>]*>\s*)*src/jobs/cleanup\.ts:7(?!\d))(?=[\s\S]*stale-cache\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*exit\s*(?:<[^>]*>\s*)*·\s*(?:<[^>]*>\s*)*unreachable\s*(?:<[^>]*>\s*)*src/jobs/cleanup\.ts:20(?!\d))'
target: { source: file, path: job-map.html }
---
