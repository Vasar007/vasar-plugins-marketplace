---
type: regex
pattern: '# Code flow map:[\s\S]*\n## Counts[\s\S]*\n## Legend[\s\S]*\n## Flows[\s\S]*\n## Flow: \S[\s\S]*\n## Not in the code[\s\S]*\n## Notes'
target: { source: file, path: order-flow.md }
---
