---
type: regex
pattern: '^(?=[\s\S]*▶[ \t]+reserving[ \t]+·[ \t]+start[^\n]*src/orders/worker\.py:(?:8|56)(?!\d))(?=[\s\S]*on-hold[ \t]+·[ \t]+unreachable[^\n]*worker\.py:\d+)(?=[\s\S]*shipped[ \t]+·[ \t]+exit[^\n]*worker\.py:\d+)'
target: { source: file, path: order-flow.md }
---
