---
type: regex
pattern: '<h1[^>]*>(?:\s|<[^>]*>)*Code flow map:[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Counts\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Legend\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Flows\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Flow: build\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Flow: publish\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Flow: cleanup\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Not in the code\b[\s\S]*<h2[^>]*>(?:\s|<[^>]*>)*Notes\b'
target: { source: file, path: job-map.html }
---
