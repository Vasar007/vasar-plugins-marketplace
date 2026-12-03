---
type: regex
pattern: '^(?=[\s\S]*run-cleanup(?:\s|&[#\w]+\W|<[^>]*>)*runs(?:\s|&[#\w]+\W|<[^>]*>)*cleanup)(?=[\s\S]*(?:→|&rarr\W)(?:\s|&[#\w]+\W|<[^>]*>)*compile(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:21(?!\d))(?=[\s\S]*(?:→|&rarr\W)(?:\s|&[#\w]+\W|<[^>]*>)*built(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:39(?!\d))(?=[\s\S]*(?:→|&rarr\W)(?:\s|&[#\w]+\W|<[^>]*>)*published(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/publish\.ts:32(?!\d))(?=[\s\S]*on channel(?:\s|&[#\w]+\W|<[^>]*>)*├(?:\s|&[#\w]+\W|<[^>]*>)*stable(?:\s|&[#\w]+\W|<[^>]*>)*(?:→|&rarr\W)(?:\s|&[#\w]+\W|<[^>]*>)*upload(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/publish\.ts:13(?!\d))(?=[\s\S]*└(?:\s|&[#\w]+\W|<[^>]*>)*nightly(?:\s|&[#\w]+\W|<[^>]*>)*(?:→|&rarr\W)(?:\s|&[#\w]+\W|<[^>]*>)*published(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/publish\.ts:14(?!\d))'
target: { source: file, path: job-map.html }
---
