---
type: regex
pattern: 'Flows</h2>[\s\S]*?validate(?:\s|&[#\w]+\W|<[^>]*>)*src/jobs/validate\.ts(?:\s|&[#\w]+\W|<[^>]*>)*from(?:\s|&[#\w]+\W|<[^>]*>)*src/pipeline\.ts:6(?:\s|&[#\w]+\W|<[^>]*>)*when(?:\s|&[#\w]+\W|<[^>]*>)*ingest(?:\s|&[#\w]+\W|<[^>]*>)*ends(?:\s|&[#\w]+\W|<[^>]*>)*ingested'
target: { source: file, path: code-map.html }
---
