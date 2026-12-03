---
type: regex
pattern: '^(?=[\s\S]*▶(?:\s|&[#\w]+\W|<[^>]*>)*check-out(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*start(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:8(?!\d))(?=[\s\S]*compile(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:23(?!\d))(?=[\s\S]*build-failed(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*exit(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/build\.ts:47(?!\d))(?=[\s\S]*▶(?:\s|&[#\w]+\W|<[^>]*>)*pick-channel(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*start(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/publish\.ts:7(?!\d))(?=[\s\S]*▶(?:\s|&[#\w]+\W|<[^>]*>)*sweep(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*start(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*exit(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/cleanup\.ts:7(?!\d))(?=[\s\S]*stale-cache(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*exit(?:\s|&[#\w]+\W|<[^>]*>)*·(?:\s|&[#\w]+\W|<[^>]*>)*unreachable(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/cleanup\.ts:20(?!\d))'
target: { source: file, path: job-map.html }
---
