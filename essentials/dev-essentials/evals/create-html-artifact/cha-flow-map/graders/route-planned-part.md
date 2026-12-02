---
type: regex
pattern: '<h2[^>]*>(?:\s|<[^>]*>)*Not in the code[\s\S]*LockHeld\s*(?:<[^>]*>\s*)*⇢\s*(?:<[^>]*>\s*)*stale-cache[^\n]*?cleanup\.ts:19'
target: { source: file, path: job-map.html }
---
