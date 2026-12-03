---
type: regex
pattern: '^(?=[\s\S]*(?:NetworkDown(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)26(?!\d|px)|(?::|#L|\bL|\blines?\s)26(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?NetworkDown))(?=[\s\S]*(?:QuotaExceeded(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)27(?!\d|px)|(?::|#L|\bL|\blines?\s)27(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?QuotaExceeded))(?=[\s\S]*(?:SignatureInvalid(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)31(?!\d|px)|(?::|#L|\bL|\blines?\s)31(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?SignatureInvalid))(?=[\s\S]*(?:LockHeld(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)14(?!\d|px)|(?::|#L|\bL|\blines?\s)14(?!\d|px)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?LockHeld))'
target: { source: file, path: job-map.html }
---
