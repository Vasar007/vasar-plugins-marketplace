---
type: regex
pattern: '## Not in the code[\s\S]*CardTimeout[ \t]+⇢[ \t]+on-hold[^\n]*worker\.py:30(?=[\s\S]*LabelRejected[ \t]+⇢[ \t]+refunded[^\n]*worker\.py:41)'
target: { source: file, path: order-flow.md }
---
