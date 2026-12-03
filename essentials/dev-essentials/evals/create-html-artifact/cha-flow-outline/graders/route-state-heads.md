---
type: regex
pattern: '^(?=[\s\S]*▶[ \t]+reserving[ \t]+·[ \t]+start[ \t]+src/orders/worker\.py:8(?!\d))(?=[\s\S]*on-hold[ \t]+·[ \t]+unreachable[ \t]+src/orders/worker\.py:47(?!\d))(?=[\s\S]*shipped[ \t]+·[ \t]+exit[ \t]+src/orders/worker\.py:5(?!\d))'
target: { source: file, path: order-flow.md }
---
