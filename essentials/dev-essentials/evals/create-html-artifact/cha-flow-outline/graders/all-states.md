---
type: regex
pattern: '^(?=[\s\S]*(?<![\w-])reserving(?![\w-]))(?=[\s\S]*(?<![\w-])charging(?![\w-]))(?=[\s\S]*(?<![\w-])packing(?![\w-]))(?=[\s\S]*(?<![\w-])shipped(?![\w-]))(?=[\s\S]*(?<![\w-])backordered(?![\w-]))(?=[\s\S]*(?<![\w-])cancelled(?![\w-]))(?=[\s\S]*(?<![\w-])failed(?![\w-]))(?=[\s\S]*(?<![\w-])on-hold(?![\w-]))'
target: { source: file, path: order-flow.md }
---
