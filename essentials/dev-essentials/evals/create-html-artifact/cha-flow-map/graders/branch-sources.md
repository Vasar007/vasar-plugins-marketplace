---
type: regex
pattern: '^(?=[\s\S]*(?:(?<![\w-])stable(?![\w-])(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)13(?!\d|px)|(?::|#L|\bL|\blines?\s)13(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?<![\w-])stable(?![\w-])))(?=[\s\S]*(?:(?<![\w-])nightly(?![\w-])(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)14(?!\d|px)|(?::|#L|\bL|\blines?\s)14(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?<![\w-])nightly(?![\w-])))'
target: { source: file, path: job-map.html }
---
