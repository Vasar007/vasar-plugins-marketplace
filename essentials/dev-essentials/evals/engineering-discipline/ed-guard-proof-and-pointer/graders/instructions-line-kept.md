---
type: regex
pattern: '^- Billing code reads the time only through `billing\.clock\.now\(\)`\. Never call `datetime\.now\(\)` in `billing/`, because the tests fix the time through the clock\.$'
flags: m
target: { source: file, path: AGENTS.md }
---
