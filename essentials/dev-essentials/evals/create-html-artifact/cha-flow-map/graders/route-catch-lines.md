---
type: regex
pattern: '^(?=[\s\S]*catch(?:\s|&[#\w]+\W|<[^>]*>)*BuildTimeout(?:\s|&[#\w]+\W|<[^>]*>)*(?:⇥|&#8677\W)(?:\s|&[#\w]+\W|<[^>]*>)*build-failed(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:38(?!\d))(?=[\s\S]*catch(?:\s|&[#\w]+\W|<[^>]*>)*SignatureInvalid(?:\s|&[#\w]+\W|<[^>]*>)*(?:⇥|&#8677\W)(?:\s|&[#\w]+\W|<[^>]*>)*upload-failed(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/publish\.ts:31(?!\d))(?=[\s\S]*on abort(?:\s|&[#\w]+\W|<[^>]*>)*(?:⇥|&#8677\W)(?:\s|&[#\w]+\W|<[^>]*>)*build-failed(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:6(?!\d))'
target: { source: file, path: job-map.html }
---
