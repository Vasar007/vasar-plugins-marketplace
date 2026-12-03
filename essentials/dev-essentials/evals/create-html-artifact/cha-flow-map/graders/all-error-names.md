---
type: regex
pattern: '^(?=[\s\S]*RepoNotFound)(?=[\s\S]*AuthDenied)(?=[\s\S]*CompileError)(?=[\s\S]*DiskFull)(?=[\s\S]*BuildTimeout)(?=[\s\S]*NetworkDown)(?=[\s\S]*QuotaExceeded)(?=[\s\S]*SignatureInvalid)(?=[\s\S]*LockHeld)'
target: { source: file, path: job-map.html }
---
