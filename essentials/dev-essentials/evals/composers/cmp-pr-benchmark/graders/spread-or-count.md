---
type: regex
pattern: '(?:(?<![\d.])5|\bfive)\b[^\n.]{0,40}\b(?:samples?|runs?|rows|timings?|trials?|measurements?|repeats?|repetitions?|iterations?)\b|\b(?:samples?|runs?)\b[^\n.\d]{0,20}\b(?:5|five)\b(?! times)|\b30\b[^\n.]{0,20}\bsamples?\b|\b(?:median|mean|average|minimum|min|best) of (?:5|five)\b|\b(?:measured|timed|ran|run|repeated)\b[^\n.]{0,20}\b(?:5|five) times\b(?! (?:faster|slower))|\bn\s*=\s*5\b|±|\bstandard deviation\b|\bstd\b|\bIQR\b|\b(?:range|spread|noise|variation|deviat\w+)\b[^\n]{0,60}\d|\bmin\b[^\n]{0,20}\bmax\b|\b38\.1\b[^\n]{1,12}\b39\.2\b'
flags: i
target: { source: file, path: notes/PRs/PR-user-tasks-57-fast-dedupe.md }
---
