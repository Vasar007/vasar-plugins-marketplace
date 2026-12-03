---
type: regex
pattern: '^(?=[\s\S]*on order\.payment\n[ \t]*├ invoice[ \t]+→[^\n]*\n[ \t]*└ else[ \t]+→)(?=[\s\S]*→[ \t]+packing[ \t]+src/orders/worker\.py:18(?!\d))(?=[\s\S]*→[ \t]+charging[ \t]+src/orders/worker\.py:20(?!\d))(?=[\s\S]*→[ \t]+packing[ \t]+src/orders/worker\.py:33(?!\d))(?=[\s\S]*→[ \t]+shipped[ \t]+src/orders/worker\.py:44(?!\d))(?=[\s\S]*→[ \t]+cancelled[ \t]+src/orders/worker\.py:49(?!\d))(?=[\s\S]*catch Exception[ \t]+⇥[ \t]+failed[ \t]+src/orders/worker\.py:61(?!\d))'
target: { source: file, path: order-flow.md }
---
