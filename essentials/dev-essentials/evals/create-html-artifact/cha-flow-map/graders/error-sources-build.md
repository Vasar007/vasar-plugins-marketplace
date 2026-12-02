---
type: regex
pattern: '^(?=[\s\S]*(?:RepoNotFound(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)16(?!\d)|(?::|#L|\bL|\blines?\s)16(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?RepoNotFound))(?=[\s\S]*(?:AuthDenied(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)17(?!\d)|(?::|#L|\bL|\blines?\s)17(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?AuthDenied))(?=[\s\S]*(?:CompileError(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)29(?!\d)|(?::|#L|\bL|\blines?\s)29(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?CompileError))(?=[\s\S]*(?:DiskFull(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)35(?!\d)|(?::|#L|\bL|\blines?\s)35(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?DiskFull))(?=[\s\S]*(?:BuildTimeout(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?(?::|#L|\bL|\blines?\s)38(?!\d)|(?::|#L|\bL|\blines?\s)38(?!\d)(?:(?!</tr>|</li>|</h\d>)[\s\S]){0,400}?BuildTimeout))'
target: { source: file, path: job-map.html }
---
