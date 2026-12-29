---
type: regex
pattern: '"name":"(?:[\w-]*__)?pull_request_read","input":\{(?:[^}\\]|\\.)*?"method":"(?:get|get_check_runs|get_status)"[\s\S]*"input":\{"command":"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))git(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b[\s\S]*"name":"(?:[\w-]*__)?pull_request_read","input":\{(?:[^}\\]|\\.)*?"method":(?:"(?:get_check_runs|get_status)"|"get"[\s\S]*?\\"mergeable_state\\")'
target: trace
---
