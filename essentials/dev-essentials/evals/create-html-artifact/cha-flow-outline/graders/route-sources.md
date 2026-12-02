---
type: regex
pattern: '^(?=[\s\S]*(?:(?<![\w-])invoice(?![\w-])(?:(?!\n\s*\n)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)1[78](?!\d)|(?::|#L|\bL|\blines?\s)1[78](?!\d)(?:(?!\n\s*\n)[\s\S]){0,400}?(?<![\w-])invoice(?![\w-])))(?=[\s\S]*(?::|#L|\bL|\blines?\s)33(?!\d))(?=[\s\S]*(?::|#L|\bL|\blines?\s)44(?!\d))(?=[\s\S]*(?::|#L|\bL|\blines?\s)49(?!\d))'
target: { source: file, path: order-flow.md }
---
