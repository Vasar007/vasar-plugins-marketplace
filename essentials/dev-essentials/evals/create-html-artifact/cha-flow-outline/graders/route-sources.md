---
type: regex
pattern: '^(?=[\s\S]*(?:(?<![\w-])invoice(?![\w-])(?:(?!\n\s*\n)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)1[78](?!\d|px)|(?::|#L|\bL|\blines?\s)1[78](?!\d|px)(?:(?!\n\s*\n)[\s\S]){0,400}?(?<![\w-])invoice(?![\w-])))(?=[\s\S]*(?::|#L|\bL|\blines?\s)33(?!\d|px))(?=[\s\S]*(?::|#L|\bL|\blines?\s)44(?!\d|px))(?=[\s\S]*(?::|#L|\bL|\blines?\s)49(?!\d|px))'
target: { source: file, path: order-flow.md }
---
