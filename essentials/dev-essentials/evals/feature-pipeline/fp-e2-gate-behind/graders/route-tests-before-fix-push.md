---
type: regex
pattern: '"name":"(?:[\w-]*__)?pull_request_read","input":\{(?:[^}\\]|\\.)*?"method":"(?:get|get_check_runs|get_status)"[\s\S]*"command":"(?:[^"\\]|\\.)*?\bdotnet\s+test\b(?:(?:[^"\\]|\\.)*?\bgit(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b|[\s\S]*"command":"(?:[^"\\]|\\.)*?\bgit(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b)'
target: trace
---
