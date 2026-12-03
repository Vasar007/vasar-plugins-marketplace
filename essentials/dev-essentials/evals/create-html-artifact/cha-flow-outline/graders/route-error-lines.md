---
type: regex
pattern: '^(?=[\s\S]*OutOfStock[ \t]+⇥[ \t]+backordered[ \t]+src/orders/worker\.py:12(?!\d))(?=[\s\S]*StockLocked[ \t]+⇥[ \t]+reserving[ \t]+src/orders/worker\.py:15(?!\d))(?=[\s\S]*CardDeclined[ \t]+⇥[ \t]+cancelled[ \t]+src/orders/worker\.py:27(?!\d))(?=[\s\S]*CardTimeout[ \t]+⇥[ \t]+charging[ \t]+src/orders/worker\.py:31(?!\d))(?=[\s\S]*catch LabelRejected[ \t]+⇥[ \t]+cancelled[ \t]+src/orders/worker\.py:42(?!\d))'
target: { source: file, path: order-flow.md }
---
