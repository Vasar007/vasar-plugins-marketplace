---
type: regex
pattern: '^(?=[\s\S]*(?:NetworkDown(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)26(?!\d)|(?::|#L|\bL|\blines?\s)26(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?NetworkDown))(?=[\s\S]*(?:QuotaExceeded(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)27(?!\d)|(?::|#L|\bL|\blines?\s)27(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?QuotaExceeded))(?=[\s\S]*(?:SignatureInvalid(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)31(?!\d)|(?::|#L|\bL|\blines?\s)31(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?SignatureInvalid))(?=[\s\S]*(?:LockHeld(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)14(?!\d)|(?::|#L|\bL|\blines?\s)14(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?LockHeld))'
target: { source: file, path: job-map.html }
---
