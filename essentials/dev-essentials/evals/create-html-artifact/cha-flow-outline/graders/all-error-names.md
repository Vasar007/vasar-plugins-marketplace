---
type: regex
pattern: '^(?=[\s\S]*OutOfStock)(?=[\s\S]*StockLocked)(?=[\s\S]*CardDeclined)(?=[\s\S]*CardTimeout)(?=[\s\S]*LabelRejected)'
target: { source: file, path: order-flow.md }
---
